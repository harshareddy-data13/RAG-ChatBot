"""Facade module for backward compatibility.

`backend/app.py` imports functions from `backend.rag_engine`. This file re-exports
the same public API, while the implementation is split across focused modules.
"""

import sys
from pathlib import Path

# Ensure backend modules can be imported
backend_dir = Path(__file__).parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from chat import ask_question
from compare import compare_documents
from document_loader import load_document
from extraction import extract_and_compare, extract_from_document
from summary import summarize_documents
from vectorstore import (
    create_vector_store,
    load_vector_store,
    rebuild_vector_store_from_uploads,
)

__all__ = [
    "load_document",
    "create_vector_store",
    "rebuild_vector_store_from_uploads",
    "ask_question",
    "summarize_documents",
    "compare_documents",
    "extract_from_document",
    "extract_and_compare",
    "load_vector_store",
]

