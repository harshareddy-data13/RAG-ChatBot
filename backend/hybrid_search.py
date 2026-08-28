import re

from langchain_core.documents.base import Document
import sys
from pathlib import Path

# Ensure backend modules can be imported
backend_dir = Path(__file__).parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from vectorstore import load_vector_store


def _tokenize(text: str):
    return re.findall(r"\w+", text.lower())


def hybrid_search(query: str, top_k: int = 5, bm25_threshold: float = 1.0):
    db, bm25_data = load_vector_store()

    # Semantic search via FAISS (db can be None in BM25-only mode)
    semantic_docs = []
    if db is not None:
        try:
            semantic_docs = db.similarity_search(query, k=top_k)
        except Exception:
            semantic_docs = []

    # Keyword search via BM25
    bm25_docs = []
    if bm25_data:
        tokenized_q = _tokenize(query)
        scores = bm25_data["bm25"].get_scores(tokenized_q)
        ranked = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)

        for idx, score in ranked[: top_k * 2]:
            if score >= bm25_threshold:
                src = bm25_data.get("sources", [None] * len(bm25_data.get("texts", [])))[
                    idx
                ]
                bm25_docs.append(
                    Document(
                        page_content=bm25_data["texts"][idx],
                        metadata={"source": src},
                    )
                )

    # Merge results, preserving order and deduplicating by content
    seen = set()
    merged = []
    for d in (semantic_docs + bm25_docs):
        content = getattr(d, "page_content", str(d))
        if content not in seen:
            seen.add(content)
            merged.append(d)
        if len(merged) >= top_k:
            break

    return merged

