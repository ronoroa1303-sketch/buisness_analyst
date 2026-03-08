import os
from typing import List, Optional
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from rag.embedding_model import get_embedding_model
from rag.document_loader import load_and_split_documents
from utils.logger import logger

# Resolve absolute path from this file's location to the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_PATH = os.path.join(PROJECT_ROOT, "data", "faiss_index")

def build_or_load_vector_store() -> Optional[FAISS]:
    """Initializes and returns the FAISS vector store. Builds one if it doesn't exist."""
    embeddings = get_embedding_model()
    
    if os.path.exists(INDEX_PATH):
        logger.info(f"Loading existing FAISS index from {INDEX_PATH}")
        try:
            vector_store = FAISS.load_local(
                INDEX_PATH, 
                embeddings, 
                allow_dangerous_deserialization=True # Required for local loading, but safe since we built it
            )
            return vector_store
        except Exception as e:
            logger.error(f"Failed to load FAISS index: {e}")
            return None
            
    logger.info("No existing index found. Building a new FAISS index...")
    chunks = load_and_split_documents()
    
    if not chunks:
        logger.warning("No documents to index. RAG will not work until documents are added.")
        return None
        
    try:
        vector_store = FAISS.from_documents(chunks, embeddings)
        vector_store.save_local(INDEX_PATH)
        logger.info(f"Saved new FAISS index to {INDEX_PATH}")
        return vector_store
    except Exception as e:
        logger.error(f"Failed to build vector store: {e}")
        return None

def retrieve_context(query: str, k: int = 4) -> str:
    """Retrieves relevant document chunks for a given query."""
    vector_store = build_or_load_vector_store()
    
    if not vector_store:
        return ""
        
    docs = vector_store.similarity_search(query, k=k)
    context = "\n\n".join([f"Source: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}" for doc in docs])
    return context
