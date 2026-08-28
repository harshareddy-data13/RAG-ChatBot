import pickle
import shutil
from pathlib import Path
import sys

from langchain_core.documents.base import Document
from langchain_community.vectorstores import FAISS
from rank_bm25 import BM25Okapi

# Ensure backend modules can be imported
backend_dir = Path(__file__).parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from config import BM25_FILE, DOCS_FILE, UPLOADS_DIR, SUPPORTED_EXT, VECTORSTORE_DIR
from embeddings import get_embeddings
from document_loader import load_document

import re
import logging

logger = logging.getLogger(__name__)

# Monkey-patch for Pydantic v1 compatibility with pickled models
try:
    import pydantic.v1 as pydantic_v1
    original_setstate = pydantic_v1.BaseModel.__setstate__
    
    def patched_setstate(self, state):
        """Handle missing __fields_set__ in pickled Pydantic models"""
        if isinstance(state, dict):
            # Ensure __fields_set__ exists
            if '__fields_set__' not in state:
                state['__fields_set__'] = set(state.keys()) - {'__dict__', '__fields_set__'}
                logger.debug("Patched missing __fields_set__ during unpickling")
        original_setstate(self, state)
    
    pydantic_v1.BaseModel.__setstate__ = patched_setstate
except Exception as e:
    logger.debug(f"Could not patch Pydantic: {e}")


def _tokenize(text: str):
    return re.findall(r"\w+", text.lower())


def create_vector_store(docs, merge_existing: bool = True):
    """Persist incoming chunks and rebuild a FAISS index.

    If merge_existing is True, new docs append to the existing persisted corpus.

    Otherwise the vectorstore is rebuilt from the provided docs only.
    """

    VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)

    existing = []
    if merge_existing and DOCS_FILE.exists():
        try:
            with open(DOCS_FILE, "rb") as f:
                existing = pickle.load(f)

            # Normalize old persisted items into dicts
            normalized = []
            for item in existing:
                if isinstance(item, dict):
                    normalized.append(item)
                else:
                    text = getattr(item, "page_content", str(item))
                    meta = getattr(item, "metadata", {}) or {}
                    normalized.append({"text": text, "metadata": meta})
            existing = normalized
        except Exception:
            existing = []

    # Append new docs (store as simple dicts)
    for d in docs:
        meta = d.metadata if hasattr(d, "metadata") else {}
        existing.append({"text": d.page_content, "metadata": meta})

    # Save combined documents
    with open(DOCS_FILE, "wb") as f:
        pickle.dump(existing, f)

    # Recreate FAISS index from all documents
    all_docs = [
        Document(page_content=item["text"], metadata=item.get("metadata", {}))
        for item in existing
    ]

    emb = get_embeddings()
    vector_db = FAISS.from_documents(all_docs, emb)
    vector_db.save_local(str(VECTORSTORE_DIR))

    # Build BM25 index for keyword search (hybrid retrieval) with sources
    texts = [item["text"] for item in existing]
    tokenized = [_tokenize(t) for t in texts]
    sources = [item.get("metadata", {}).get("source", "unknown") for item in existing]
    try:
        bm25 = BM25Okapi(tokenized)
        with open(BM25_FILE, "wb") as f:
            pickle.dump(
                {"texts": texts, "tokenized": tokenized, "sources": sources},
                f,
            )
    except Exception:
        pass

    return vector_db


def _load_saved_documents():
    if not DOCS_FILE.exists():
        return []

    try:
        with open(DOCS_FILE, "rb") as f:
            existing = pickle.load(f)
    except Exception:
        return []

    normalized = []
    for item in existing:
        if isinstance(item, dict):
            normalized.append(item)
        else:
            text = getattr(item, "page_content", str(item))
            meta = getattr(item, "metadata", {}) or {}
            normalized.append({"text": text, "metadata": meta})

    return normalized


def load_vector_store():
    if not VECTORSTORE_DIR.exists():
        raise RuntimeError(
            "Vectorstore not found. Upload a document first so the FAISS index is created."
        )

    # Try semantic (FAISS) embeddings. If embeddings are unavailable, we will
    # still allow BM25-only retrieval.
    emb = None
    try:
        emb = get_embeddings()
    except Exception as e:
        logger.warning(f"Embeddings unavailable; falling back to BM25-only. {e}")

    # Try to load with error recovery
    try:

        logger.info("Attempting to load FAISS index...")
        db = FAISS.load_local(
            str(VECTORSTORE_DIR),
            emb,
            allow_dangerous_deserialization=True,
        )
        logger.info("Successfully loaded FAISS index")
    except (KeyError, EOFError, pickle.UnpicklingError) as e:

        logger.warning(f"Failed to load FAISS index: {e}. Attempting recovery...")
        
        # Try to rebuild from saved documents
        try:
            saved_docs = _load_saved_documents()
            if saved_docs:
                logger.info(f"Rebuilding vector store from {len(saved_docs)} saved documents...")
                
                # Convert dict docs back to Document objects
                docs = []
                for item in saved_docs:
                    if isinstance(item, dict):
                        doc = Document(
                            page_content=item.get("text", ""),
                            metadata=item.get("metadata", {})
                        )
                    else:
                        doc = item
                    docs.append(doc)
                
                if docs:
                    # Rebuild the vector store
                    create_vector_store(docs, merge_existing=False)
                    logger.info("Vector store rebuilt successfully")
                    
                    # Load the newly created store (only if embeddings are available)
                    if emb is None:
                        raise RuntimeError(
                            "Embeddings are unavailable, so FAISS index cannot be used."
                        )

                    db = FAISS.load_local(
                        str(VECTORSTORE_DIR),
                        emb,
                        allow_dangerous_deserialization=True,
                    )

                else:
                    raise RuntimeError("No documents available to rebuild vector store")
            else:
                raise RuntimeError("Could not recover vector store - no saved documents found")
        except Exception as recovery_err:
            logger.exception(f"Recovery failed: {recovery_err}")
            raise RuntimeError(
                f"Vector store corrupted and recovery failed: {str(recovery_err)}"
            )
    except Exception as e:
        logger.exception(f"Unexpected error loading vector store: {e}")
        raise RuntimeError(f"Error loading vector store: {str(e)}")

    bm25_data = None
    if BM25_FILE.exists():
        try:
            with open(BM25_FILE, "rb") as f:
                bm25_data = pickle.load(f)
                bm25_data["bm25"] = BM25Okapi(bm25_data["tokenized"])
        except Exception as e:
            logger.warning(f"Failed to load BM25 data: {e}")
            bm25_data = None

    return db, bm25_data


def rebuild_vector_store_from_uploads():
    docs = []
    if UPLOADS_DIR.exists():
        for file_path in sorted(UPLOADS_DIR.iterdir()):
            if (
                file_path.is_file()
                and file_path.suffix.lower() in SUPPORTED_EXT
            ):
                docs.extend(load_document(str(file_path)))

    if not docs:
        if VECTORSTORE_DIR.exists():
            shutil.rmtree(VECTORSTORE_DIR)
        return None

    return create_vector_store(docs, merge_existing=False)


def get_saved_documents():
    # used by compare/extraction
    return _load_saved_documents()

