import json
from langchain_google_genai import ChatGoogleGenerativeAI
from utils.prompt_templates import SECURITY_PROMPT
from config.settings import settings
from utils.logger import logger

class SecurityAgent:
    def __init__(self):
        # We use a fast, cheap model for the firewall
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            api_key=settings.GOOGLE_API_KEY,
            temperature=0
        )
        self.chain = SECURITY_PROMPT | self.llm

    def check_input(self, user_input: str) -> dict:
        """Evaluates input for prompt injection and SQL injection."""
        try:
            # We want unstructured json output parsed
            response = self.chain.invoke({"user_input": user_input})
            content = response.content.strip().strip("```json").strip("```")
            result = json.loads(content)
            
            # Ensure keys exist
            is_safe = result.get("is_safe", False)
            reason = result.get("reason", "")
            
            if not is_safe:
                logger.warning(f"Security blocked input: {reason}")
            
            return {"is_safe": is_safe, "reason": reason}
            
        except Exception as e:
            logger.error(f"Security Agent failure (fail open for now): {e}")
            # In a strict production environment, we might fail closed mode. 
            # For this prototype, we log the error but allow it to proceed if the JSON parsing fails.
            return {"is_safe": True, "reason": f"Agent parsing error ignored: {e}"}
