import streamlit as st
import plotly.io as pio
from typing import Dict, Any
import json

def render_chat_message(role: str, content: str, is_markdown: bool = True):
    """Renders a standard Streamlit chat message."""
    with st.chat_message(role):
        if is_markdown:
            st.markdown(content)
        else:
            st.text(content)

def render_tool_output(result: Dict[str, Any]):
    """Renders agent specific output metadata like charts, sources or SQL."""
    
    # Render Chart if available
    chart_json = result.get("chart")
    if chart_json:
        try:
            fig = pio.from_json(chart_json)
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Failed to render chart: {e}")
            
    # Render Sources for RAG
    sources = result.get("sources", [])
    if isinstance(sources, list) and len(sources) > 0:
        with st.expander("View Document Sources"):
            for s in sources:
                st.markdown(f"- `{s}`")
                
    # Render SQL for transparency
    sql_query = result.get("sql_query")
    if sql_query:
        with st.expander("View Generated SQL"):
            st.code(sql_query, language="sql")

def initialize_ui():
    """Sets up page configs and standard sidebar."""
    st.set_page_config(
        page_title="Autonomous Business Analyst",
        page_icon="💼",
        layout="wide"
    )
    
    with st.sidebar:
        st.title("💼 AI Business Analyst")
        st.markdown(
            "This autonomous agent can analyze structured data, read business documents, "
            "and forecast future trends."
        )
        st.markdown("---")
        st.markdown("### Sample Questions")
        st.code("What was our total revenue grouped by product category?")
        st.code("Forecast total sales for the next 6 months.")
        st.code("What is the company policy on remote work?")
        
        if st.button("Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
