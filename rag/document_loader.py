import os
from typing import List
from langchain_community.document_loaders import PyPDFLoader, TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.logger import logger

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DOCS_DIR = os.path.join(PROJECT_ROOT, "data", "docs")

def load_and_split_documents(data_dir: str = DEFAULT_DOCS_DIR) -> List:
    """Loads documents from a directory and splits them into chunks."""
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        logger.warning(f"Created empty document directory at {data_dir}. Add PDFs/txt files here.")
        return []
        
    logger.info(f"Loading documents from {data_dir}")
    
    # Load PDFs and Text files
    pdf_loader = DirectoryLoader(data_dir, glob="**/*.pdf", loader_cls=PyPDFLoader)
    txt_loader = DirectoryLoader(data_dir, glob="**/*.txt", loader_cls=TextLoader)
    
    docs = []
    try:
        docs.extend(pdf_loader.load())
    except Exception as e:
        logger.error(f"Error loading PDFs: {e}")
        
    try:
        docs.extend(txt_loader.load())
    except Exception as e:
        logger.error(f"Error loading text files: {e}")
        
    if not docs:
        logger.warning(f"No documents found in {data_dir}")
        return []
        
    # Split documents
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len
    )
    splits = text_splitter.split_documents(docs)
    logger.info(f"Split {len(docs)} documents into {len(splits)} chunks.")
    
    return splits
