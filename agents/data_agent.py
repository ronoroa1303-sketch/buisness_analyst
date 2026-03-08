import pandas as pd
from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from utils.prompt_templates import SQL_GENERATION_PROMPT
from config.settings import settings
from database.query_engine import SafeQueryEngine
from utils.logger import logger

class DataAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            api_key=settings.GOOGLE_API_KEY,
            temperature=0
        )
        self.chain = SQL_GENERATION_PROMPT | self.llm
        self.query_engine = SafeQueryEngine()

    def run(self, user_input: str) -> Dict[str, Any]:
        """Translates NL to SQL, executes it, and returns results."""
        try:
            schema_context = self.query_engine.get_schema_context()
            
            # Generate SQL
            response = self.chain.invoke({
                "schema_context": schema_context,
                "user_input": user_input
            })
            
            # Clean up the output to ensure it's just raw SQL
            raw_sql = response.content.replace("```sql", "").replace("```", "").strip()
            logger.info(f"Data Agent generated SQL: {raw_sql}")
            
            # Execute SQL
            df, error = self.query_engine.execute_query(raw_sql)
            
            if error:
                return {
                    "status": "error",
                    "sql": raw_sql,
                    "error": error,
                    "data": None
                }
            
            # Convert DF to dict for JSON serialization in the graph state
            return {
                "status": "success",
                "sql": raw_sql,
                "data": df.to_dict(orient="records") if df is not None and not df.empty else None,
                "columns": list(df.columns) if df is not None else []
            }
            
        except Exception as e:
            logger.error(f"Data Agent failure: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
