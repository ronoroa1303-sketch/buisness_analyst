from typing import Dict, Any, TypedDict, Optional, List
from langgraph.graph import StateGraph, START, END
from agents.security_agent import SecurityAgent
from agents.planner_agent import PlannerAgent
from agents.data_agent import DataAgent
from agents.rag_agent import RagAgent
from agents.forecast_agent import ForecastAgent
from agents.insight_agent import InsightAgent
from agents.testing_agent import TestingAgent
from utils.logger import logger

class AgentState(TypedDict):
    """The shared state passed between LangGraph nodes."""
    user_input: str
    session_id: str
    
    # Security
    is_safe: bool
    security_reason: str
    
    # Planning
    primary_path: str
    requires_forecast: bool
    plan_details: dict
    
    # Execution
    sql_query: str
    data_results: list
    rag_context: str
    sources: list
    
    # Forecast
    forecast_dates: list
    forecast_values: list
    confidence_lower: list
    confidence_upper: list
    target_metric: str
    
    # Output
    final_answer: str
    chart_json: str
    
    # QA
    is_valid: bool
    qa_feedback: str
    error: str

# Instantiate Agents
security = SecurityAgent()
planner = PlannerAgent()
data_agent = DataAgent()
rag_agent = RagAgent()
forecast_agent = ForecastAgent()
insight = InsightAgent()
tester = TestingAgent()

# --- NODES ---

def node_security(state: AgentState):
    logger.info("--- SECURITY CHECK ---")
    result = security.check_input(state["user_input"])
    return {
        "is_safe": result["is_safe"],
        "security_reason": result["reason"]
    }

def node_planner(state: AgentState):
    logger.info("--- PLANNING ---")
    plan = planner.plan(state["user_input"])
    return {
        "primary_path": plan["primary_path"],
        "requires_forecast": plan["requires_forecast"],
        "plan_details": plan.get("plan_details", {})
    }

def node_data(state: AgentState):
    logger.info("--- DATA RETRIEVAL ---")
    res = data_agent.run(state["user_input"])
    if res["status"] == "error":
        return {"error": res["error"], "sql_query": res.get("sql", "")}
    return {
        "sql_query": res.get("sql", ""),
        "data_results": res.get("data", [])
    }

def node_rag(state: AgentState):
    logger.info("--- DOCUMENT RETRIEVAL ---")
    res = rag_agent.run(state["user_input"])
    if res["status"] == "error":
        return {"error": res.get("message", "")}
    return {
        "rag_context": res.get("message", ""),
        "sources": res.get("sources", [])
    }

def node_direct(state: AgentState):
    logger.info("--- DIRECT RESPONSE ---")
    return {"rag_context": "No specific context retrieved. Direct conversation path."}

def node_forecast(state: AgentState):
    logger.info("--- FORECASTING ---")
    res = forecast_agent.run(state.get("data_results", []))
    if res["status"] == "error":
        return {"error": res["message"]}
    return {
        "forecast_dates": res["forecast_dates"],
        "forecast_values": res["forecast_values"],
        "confidence_lower": res["confidence_lower"],
        "confidence_upper": res["confidence_upper"],
        "target_metric": res["target_metric"]
    }

def node_insight(state: AgentState):
    logger.info("--- INSIGHT GENERATION ---")
    # Build execution context for Insight Agent
    context = {}
    if state.get("data_results"): 
        context["status"] = "success"
        context["data"] = state["data_results"]
    if state.get("rag_context"): 
        context["rag_context"] = state["rag_context"]
    if state.get("forecast_values"):
        context["forecast_dates"] = state.get("forecast_dates")
        context["forecast_values"] = state.get("forecast_values")
        context["confidence_lower"] = state.get("confidence_lower")
        context["confidence_upper"] = state.get("confidence_upper")
        context["target_metric"] = state.get("target_metric")
    if state.get("sources"):
        context["sources"] = state["sources"]
        
    res = insight.run(state["user_input"], context)
    return {
        "final_answer": res.get("answer", ""),
        "chart_json": res.get("chart"),
        "sources": res.get("sources", [])
    }

def node_qa(state: AgentState):
    logger.info("--- QUALITY ASSURANCE ---")
    res = tester.evaluate(state["user_input"], state.get("final_answer", ""))
    return {
        "is_valid": res["is_valid"],
        "qa_feedback": res["feedback"]
    }

def node_error(state: AgentState):
    logger.info("--- ERROR HANDLER ---")
    return {
        "final_answer": f"I encountered an error processing your request: {state.get('error', 'Unknown Error')}"
    }

def node_security_fail(state: AgentState):
    return {
        "final_answer": f"Request blocked by security policy: {state.get('security_reason')}"
    }

# --- EDGES / ROUTING ---

def route_security(state: AgentState):
    if not state.get("is_safe", True):
        return "security_fail"
    return "planner"

def route_planner(state: AgentState):
    path = state.get("primary_path", "direct")
    if path == "data": return "data"
    if path == "rag": return "rag"
    return "direct"

def route_after_data(state: AgentState):
    if state.get("error"): return "error_handler"
    if state.get("requires_forecast", False): return "forecast"
    return "insight"

def route_after_rag(state: AgentState):
    if state.get("error"): return "error_handler"
    return "insight"
    
def route_after_forecast(state: AgentState):
    if state.get("error"): return "error_handler"
    return "insight"

def route_after_qa(state: AgentState):
    # Optional: If invalid, we could loop back to insight. 
    # For now, append the QA warning if it failed, but proceed to END to prevent infinite loops.
    if not state.get("is_valid", True):
        logger.warning("QA failed. Returning with disclaimer.")
    return END

# --- BUILD GRAPH ---

workflow = StateGraph(AgentState)

workflow.add_node("security", node_security)
workflow.add_node("security_fail", node_security_fail)
workflow.add_node("planner", node_planner)
workflow.add_node("data", node_data)
workflow.add_node("rag", node_rag)
workflow.add_node("direct", node_direct)
workflow.add_node("forecast", node_forecast)
workflow.add_node("insight", node_insight)
workflow.add_node("qa", node_qa)
workflow.add_node("error_handler", node_error)

# Graph connections
workflow.add_edge(START, "security")
workflow.add_conditional_edges("security", route_security)
workflow.add_conditional_edges("planner", route_planner, {"data": "data", "rag": "rag", "direct": "direct"})

workflow.add_conditional_edges("data", route_after_data)
workflow.add_conditional_edges("rag", route_after_rag)
workflow.add_edge("direct", "insight")

workflow.add_conditional_edges("forecast", route_after_forecast)

workflow.add_edge("error_handler", END)
workflow.add_edge("security_fail", END)

workflow.add_edge("insight", "qa")
workflow.add_conditional_edges("qa", route_after_qa)

# Compile
app_graph = workflow.compile()

def run_agent_workflow(user_query: str, session_id: str = "default") -> dict:
    """Entry point for the Streamlit UI."""
    initial_state = AgentState(
        user_input=user_query,
        session_id=session_id
    )
    
    try:
        final_state = app_graph.invoke(initial_state)
        
        # Format output for UI
        answer = final_state.get("final_answer", "No response generated.")
        if not final_state.get("is_valid", True):
             answer += f"\n\n*(Note: Our QA checks noted this answer might not be perfect: {final_state.get('qa_feedback')})*"
             
        return {
            "answer": answer,
            "chart": final_state.get("chart_json"),
            "sources": final_state.get("sources", []),
            "path_taken": final_state.get("primary_path", "unknown"),
            "sql_query": final_state.get("sql_query")
        }
    except Exception as e:
        logger.exception("Graph execution failed catastrophically.")
        return {
            "answer": f"A system error occurred: {str(e)}",
            "chart": None,
            "sources": [],
            "path_taken": "error"
        }
