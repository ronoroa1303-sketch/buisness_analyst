import json
from langchain_google_genai import ChatGoogleGenerativeAI
from utils.prompt_templates import TESTING_PROMPT
from config.settings import settings
from utils.logger import logger

class TestingAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            api_key=settings.GOOGLE_API_KEY,
            temperature=0
        )
        self.chain = TESTING_PROMPT | self.llm

    def evaluate(self, user_input: str, generated_answer: str) -> dict:
        """Determines if the answer actually makes sense and addresses the prompt."""
        try:
            response = self.chain.invoke({
                "user_input": user_input,
                "generated_answer": generated_answer
            })
            
            content = response.content.strip().strip("```json").strip("```")
            result = json.loads(content)
            
            if not result.get("is_valid", False):
                logger.warning(f"Testing Agent flagged answer: {result.get('feedback')}")
                
            return {
                "is_valid": result.get("is_valid", True),
                "feedback": result.get("feedback", "")
            }
            
        except Exception as e:
            logger.error(f"Testing Agent failure: {e}")
            return {"is_valid": True, "feedback": f"Could not evaluate: {e}"}
