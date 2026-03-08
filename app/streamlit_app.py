import streamlit as st
import sys
import os
import time

# Ensure project root is in sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.graph import run_agent_workflow
from app.ui_components import initialize_ui, render_chat_message, render_tool_output
from utils.validation import UserQueryPayload, validate_input
from config.settings import settings

# Rate limiting dictionary (IP -> last_request_time, count)
# In production, use Redis. Here we use an in-memory dictionary.
if "rate_limit_db" not in st.session_state:
    st.session_state.rate_limit_db = {}

def check_rate_limit(client_ip: str) -> bool:
    """Implement basic rate limiting."""
    now = time.time()
    user_data = st.session_state.rate_limit_db.get(client_ip, {"count": 0, "window_start": now})
    
    # Reset window if 60s passed
    if now - user_data["window_start"] > 60:
        user_data = {"count": 0, "window_start": now}
        
    if user_data["count"] >= settings.MAX_REQUESTS_PER_MINUTE:
        return False
        
    user_data["count"] += 1
    st.session_state.rate_limit_db[client_ip] = user_data
    return True

# Initialize Streamlit Page Config
initialize_ui()
st.title("Ask your Business Analyst")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    render_chat_message(message["role"], message["content"])
    if "agent_result" in message:
        render_tool_output(message["agent_result"])

# Accept user input
if prompt := st.chat_input("Ask a business question..."):
    
    # 1. IP & Rate Limiting Check (Streamlit Hack for IP)
    # Note: st.experimental_get_query_params is deprecated
    client_ip = st.context.headers.get("X-Forwarded-For", "127.0.0.1").split(',')[0]
    
    if not check_rate_limit(client_ip):
        st.error(f"Rate limit exceeded. Max {settings.MAX_REQUESTS_PER_MINUTE} requests per minute. Please try again later.")
        st.stop()
        
    # 2. Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # 3. Display user message in chat message container
    render_chat_message("user", prompt)

    # 4. Validate input
    if not validate_input(prompt):
        error_msg = "Invalid input detected. Please provide a standard text question."
        render_chat_message("assistant", error_msg)
        st.session_state.messages.append({"role": "assistant", "content": error_msg})
        st.stop()
        
    # 5. Execute Graph Processing
    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            session_id = st.session_state.get("session_id", "session_123")
            
            # Pydantic validation of payload
            payload = UserQueryPayload(query=prompt, session_id=session_id)
            
            # Run Graph
            result = run_agent_workflow(payload.query, session_id=payload.session_id)
            
            # Display answer
            st.markdown(result["answer"])
            
            # Display charts / tools
            render_tool_output(result)

            # 6. Save response to context
            st.session_state.messages.append({
                "role": "assistant", 
                "content": result["answer"],
                "agent_result": result
            })
