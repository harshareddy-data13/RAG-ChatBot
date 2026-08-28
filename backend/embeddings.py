"""Embeddings initialization.

This project primarily uses embeddings for FAISS semantic search.
When embeddings cannot be initialized (offline env, model download blocked,
proxy/TLS issues, etc.), we want the API to keep working in BM25-only mode.

Set EMBEDDINGS_MODE=bm25_only to disable embeddings completely.
"""

import os
from typing import Optional

from langchain_community.embeddings import HuggingFaceEmbeddings

_embeddings: Optional[HuggingFaceEmbeddings] = None
_embeddings_error: Optional[str] = None


def _embeddings_mode() -> str:
    return os.getenv("EMBEDDINGS_MODE", "hf").strip().lower()


def get_embeddings():
    """Return embeddings instance or raise RuntimeError with cached error."""

    global _embeddings, _embeddings_error

    mode = _embeddings_mode()
    if mode == "bm25_only":
        raise RuntimeError("Embeddings disabled (EMBEDDINGS_MODE=bm25_only).")

    if _embeddings is not None:
        return _embeddings

    if _embeddings_error is not None:
        raise RuntimeError(f"Embeddings unavailable: {_embeddings_error}")

    try:
        _embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
        )
        return _embeddings
    except Exception as e:
        _embeddings_error = str(e)
        raise RuntimeError(
            "Failed to initialize embeddings. "
            f"Error: {e}. "
            "If running offline, pre-cache the model or set EMBEDDINGS_MODE=bm25_only."
        )

