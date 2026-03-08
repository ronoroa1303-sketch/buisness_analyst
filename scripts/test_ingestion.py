import sys
import os

# Ensure the root project is in the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.document_loader import load_and_split_documents
from rag.vector_store import build_or_load_vector_store
from utils.logger import logger

def test_ingestion():
    docs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "docs")
    index_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "faiss_index")
    
    # 1. Test Document Loading
    logger.info("--- Step 1: Testing Document Loader ---")
    chunks = load_and_split_documents(docs_dir)
    if not chunks:
        logger.error("Failed to load any documents.")
        return
    logger.info(f"Success: Loaded {len(chunks)} document chunks.")
    logger.info(f"Sample chunk: {chunks[0].page_content[:150]}...\n")

    # 2. Test Vector Store Building / Fetching
    logger.info("--- Step 2: Testing Vector Store / Embeddings ---")
    
    # Remove existing index to force a rebuild for this test
    if os.path.exists(index_path):
        import shutil
        shutil.rmtree(index_path)
        logger.info("Removed existing FAISS index to force a clean test rebuild.")
        
    store = build_or_load_vector_store()
    
    if store is None:
        logger.error("Failed to build Vector Store.")
        return
        
    logger.info("Success: Built Vector Store.")
    
    # 3. Test Retrieval
    logger.info("--- Step 3: Testing Retrieval ---")
    query = "What is a large language model?"
    results = store.similarity_search(query, k=2)
    
    logger.info(f"Query: '{query}'")
    for i, res in enumerate(results):
        logger.info(f"Result {i+1} Source: {res.metadata.get('source')}")
        logger.info(f"Result {i+1} Snip: {res.page_content[:150]}...")
        
    logger.info("--- Ingestion Test Completed Successfully ---")

if __name__ == "__main__":
    import pypdf # Langchain warns if pypdf isn't installed when using PyPDFLoader
    test_ingestion()
