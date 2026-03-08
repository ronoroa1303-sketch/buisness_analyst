from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

class UserQueryPayload(BaseModel):
    """Schema for validating incoming user queries."""
    query: str = Field(..., min_length=2, max_length=1000, description="The natural language question from the user.")
    session_id: Optional[str] = Field(None, description="Unique identifier for the user session to track context.")

class AgentResponsePayload(BaseModel):
    """Standardized response schema across agents."""
    status: str = Field(..., description="Status of the agent execution (e.g., success, error).")
    data: Optional[Dict[str, Any]] = Field(None, description="Structured data output (e.g., JSON representation).")
    message: str = Field(..., description="Human-readable response message or explanation.")
    charts: Optional[List[Dict[str, Any]]] = Field(None, description="Optional Plotly chart figure dictionaries.")

def validate_input(text: str) -> bool:
    """Basic sanity check for strings."""
    if not text or not text.strip():
        return False
    # Additional heuristic checks can go here (length limit handled by Pydantic mostly)
    if len(text) > 2000: # hard buffer
        return False
    return True
