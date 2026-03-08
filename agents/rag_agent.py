from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from rag.vector_store import build_or_load_vector_store
from config.settings import settings
from utils.logger import logger

class RagAgent:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            api_key=settings.GOOGLE_API_KEY,
            temperature=0
        )
        self.vector_store = build_or_load_vector_store()
        
        system_prompt = (
            "You are an expert business assistant. Use the following pieces of retrieved context "
            "to answer the question. If you don't know the answer, say that you don't know.\n\n"
            "{context}"
        )
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}"),
        ])
        
        self.chain = self.prompt | self.llm | StrOutputParser()
        
        if self.vector_store:
            self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 4})
        else:
            self.retriever = None

    def run(self, user_input: str) -> Dict[str, Any]:
        """Retrieves documents and answers questions."""
        try:
            if not self.retriever:
                return {
                    "status": "error",
                    "message": "No document index found. Please add business documents.",
                    "sources": []
                }
                
            # Explicit LCEL-like retrieval and processing to avoid legacy langchain.chains dependency
            docs = self.retriever.invoke(user_input)
            context_text = "\n\n".join(doc.page_content for doc in docs)
            
            # Extract sources
            sources = []
            for doc in docs:
                source = doc.metadata.get("source", "Unknown")
                if source not in sources:
                    sources.append(source)
            
            # Run the unified context + prompt chain
            answer = self.chain.invoke({
                "context": context_text,
                "input": user_input
            })
            
            return {
                "status": "success",
                "message": answer,
                "sources": sources
            }
            
        except Exception as e:
            logger.error(f"RAG Agent failure: {e}")
            return {
                "status": "error",
                "message": f"Document retrieval failed: {e}",
                "sources": []
            }
