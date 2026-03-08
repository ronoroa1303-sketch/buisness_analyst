import json
from langchain_google_genai import ChatGoogleGenerativeAI
from utils.prompt_templates import PLANNER_PROMPT
from config.settings import settings
from utils.logger import logger

class PlannerAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            api_key=settings.GOOGLE_API_KEY,
            temperature=0  # Deterministic planning
        )
        self.chain = PLANNER_PROMPT | self.llm

    def plan(self, user_input: str) -> dict:
        """Determines the path of execution (Data, RAG, Forecast)."""
        try:
            response = self.chain.invoke({"user_input": user_input})
            content = response.content.strip().strip("```json").strip("```")
            plan = json.loads(content)
            
            # Default fallbacks
            primary_path = plan.get("primary_path", "direct")
            requires_forecast = plan.get("requires_forecast", False)
            
            return {
                "primary_path": primary_path,
                "requires_forecast": requires_forecast,
                "plan_details": plan
            }
        except Exception as e:
            logger.error(f"Planner Agent error: {e}")
            # Fallback routing
            return {
                "primary_path": "direct", 
                "requires_forecast": False,
                "error": str(e)
            }
