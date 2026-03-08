import pandas as pd
from typing import Tuple, Optional
from database.db_connection import engine
from utils.logger import logger
import sqlalchemy

class SafeQueryEngine:
    """Executes SQL queries against the DB and returns Pandas DataFrames safely."""
    
    def __init__(self):
        self.engine = engine
        
    def execute_query(self, query: str) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
        """
        Executes a SELECT query. Refuses non-SELECTs as a basic safeguard.
        Returns (DataFrame, ErrorMessage).
        """
        query = query.strip()
        
        # Extremely basic SQL validation - MUST be a select statement.
        if not query.lower().startswith("select"):
            msg = "Security constraint: Only SELECT queries are allowed."
            logger.warning(msg)
            return None, msg
            
        try:
            with self.engine.connect() as connection:
                df = pd.read_sql(sqlalchemy.text(query), connection)
                return df, None
        except Exception as e:
            error_msg = f"SQL Execution Error: {str(e)}"
            logger.error(error_msg)
            return None, error_msg

    def get_schema_context(self) -> str:
        """Returns the DDL schema for the LLM context."""
        from database.models import Base
        from sqlalchemy.schema import CreateTable
        
        schema_text = []
        for table in Base.metadata.sorted_tables:
            create_stmt = str(CreateTable(table).compile(self.engine)).strip()
            schema_text.append(create_stmt)
            
        return "\n\n".join(schema_text)
