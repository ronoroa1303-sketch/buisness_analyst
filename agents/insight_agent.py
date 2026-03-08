from typing import Dict, Any, List
from langchain_google_genai import ChatGoogleGenerativeAI
from utils.prompt_templates import INSIGHT_GENERATION_PROMPT
from config.settings import settings
import plotly.graph_objects as go
import json
from utils.logger import logger

class InsightAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            api_key=settings.GOOGLE_API_KEY,
            temperature=0.3
        )
        self.chain = INSIGHT_GENERATION_PROMPT | self.llm

    def run(self, user_input: str, execution_context: dict) -> Dict[str, Any]:
        """Synthesizes context into a readable answer and generates charts if applicable."""
        
        try:
            # 1. Generate text insight
            context_str = json.dumps(execution_context, indent=2)
            # Truncate if too huge
            if len(context_str) > 15000:
                context_str = context_str[:15000] + "\n...[Truncated]"
                
            response = self.chain.invoke({
                "user_input": user_input,
                "execution_context": context_str
            })
            
            insight_markdown = response.content.strip()
            
            # 2. Generate Chart if there is structured data
            chart_json = None
            
            if execution_context.get("data") and execution_context.get("status") == "success":
                # Historical data chart
                data = execution_context["data"]
                if isinstance(data, list) and len(data) > 0:
                    fig = self._generate_historical_chart(data)
                    if fig:
                        chart_json = fig.to_json()
                        
            elif execution_context.get("forecast_values"):
                # Forecast chart
                fig = self._generate_forecast_chart(execution_context)
                if fig:
                    chart_json = fig.to_json()

            return {
                "answer": insight_markdown,
                "chart": chart_json,
                "sources": execution_context.get("sources", [])
            }
            
        except Exception as e:
            logger.error(f"Insight Generation failure: {e}")
            return {
                "answer": f"I analyzed the data but encountered an error generating the final report: {e}",
                "chart": None,
                "sources": []
            }

    def _generate_historical_chart(self, data: List[dict]) -> go.Figure:
        """Heuristic generation of a simple plotly chart from a list of dicts."""
        try:
            if not data: return None
            
            keys = list(data[0].keys())
            if len(keys) < 2: return None
            
            # Let's guess X and Y
            x_col = keys[0]
            y_col = keys[1]
            
            fig = go.Figure(data=go.Bar(
                x=[row.get(x_col) for row in data],
                y=[row.get(y_col) for row in data]
            ))
            fig.update_layout(title="Historical Data Overview", xaxis_title=x_col.title(), yaxis_title=y_col.title())
            return fig
        except Exception:
            return None
            
    def _generate_forecast_chart(self, fc_context: dict) -> go.Figure:
        """Generates a Plotly chart showing the forecast with confidence intervals."""
        try:
            dates = fc_context.get("forecast_dates")
            values = fc_context.get("forecast_values")
            lower = fc_context.get("confidence_lower")
            upper = fc_context.get("confidence_upper")
            target = fc_context.get("target_metric", "Metric")
            
            fig = go.Figure()
            
            # Confidence Ribbon
            fig.add_trace(go.Scatter(
                x=dates + dates[::-1],
                y=upper + lower[::-1],
                fill='toself',
                fillcolor='rgba(0,100,80,0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                hoverinfo="skip",
                name='Confidence Interval'
            ))
            
            # Forecast Line
            fig.add_trace(go.Scatter(
                x=dates,
                y=values,
                mode='lines+markers',
                line=dict(color='rgb(0,100,80)'),
                name='Forecast'
            ))
            
            fig.update_layout(title=f"Forecast: {target}", xaxis_title="Date", yaxis_title=target.title())
            return fig
        except Exception:
            return None
