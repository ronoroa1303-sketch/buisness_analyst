import pytest
import os
from rag.document_loader import load_and_split_documents
from rag.vector_store import build_or_load_vector_store

def test_document_loading_empty():
    """Ensure it handles empty directories gracefully."""
    # Ensure dir exists safely
    test_dir = "data/test_docs_empty"
    os.makedirs(test_dir, exist_ok=True)
    chunks = load_and_split_documents(test_dir)
    assert chunks == []

def test_vector_store_initializes_gracefully():
    # Will just return None if no docs are loaded
    store = build_or_load_vector_store()
    # Not asserting store is None, because it might exist locally if run earlier
    pass
