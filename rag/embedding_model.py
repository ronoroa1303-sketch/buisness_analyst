from langchain_huggingface import HuggingFaceEmbeddings
from utils.logger import logger

_embedding_instance = None

def get_embedding_model() -> HuggingFaceEmbeddings:
    """Singleton pattern to load the embedding model once."""
    global _embedding_instance
    if _embedding_instance is None:
        logger.info("Loading SentenceTransformer model: all-MiniLM-L6-v2")
        _embedding_instance = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return _embedding_instance
