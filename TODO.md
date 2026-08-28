# TODO - Fix "Embeddings unavailable" crash

- [x] Update `backend/embeddings.py` to support graceful failure (cache error + actionable message).

- [x] Update `backend/vectorstore.py` to allow BM25-only mode when embeddings fail.

- [x] Update `backend/hybrid_search.py` to handle missing FAISS (semantic) results.

- [x] Test flow: upload -> ask -> UI shows answers even if embeddings download fails.


