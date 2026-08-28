import os
import pickle
import logging
from pathlib import Path
from typing import List

from dotenv import load_dotenv

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    # Try absolute imports (when running as a package)
    from backend.rag_engine import (
        load_document,
        create_vector_store,
        rebuild_vector_store_from_uploads,
        ask_question,
        summarize_documents,
        compare_documents,
        extract_and_compare,
    )
except (ImportError, ModuleNotFoundError):
    # Try relative imports
    try:
        from .rag_engine import (
            load_document,
            create_vector_store,
            rebuild_vector_store_from_uploads,
            ask_question,
            summarize_documents,
            compare_documents,
            extract_and_compare,
        )
    except (ImportError, ModuleNotFoundError):
        # Fall back to simple imports (backward compatibility)
        from rag_engine import (
            load_document,
            create_vector_store,
            rebuild_vector_store_from_uploads,
            ask_question,
            summarize_documents,
            compare_documents,
            extract_and_compare,
        )

# =========================================================
# Load Environment Variables
# =========================================================

# Load .env from parent directory (project root)
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing in .env file")

# =========================================================
# Logging Configuration
# =========================================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# =========================================================
# Paths & Directories
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_FOLDER = BASE_DIR / "uploads"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)

DOCS_FILE = VECTORSTORE_DIR / "documents.pkl"

# =========================================================
# FastAPI App
# =========================================================

app = FastAPI(
    title="RAG Chat API",
    version="1.0.0",
    description="Retrieval-Augmented Generation Chat Backend",
)

# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================================================
# Constants
# =========================================================

ALLOWED_EXT = {".pdf", ".docx", ".txt"}
MAX_SIZE = 10 * 1024 * 1024  # 10MB

# =========================================================
# Startup Event
# =========================================================

@app.on_event("startup")
async def startup_event():
    logger.info("RAG Backend Started Successfully")


# =========================================================
# Request Models
# =========================================================

class AskRequest(BaseModel):
    question: str
    chat_id: str = "default"


class DeleteRequest(BaseModel):
    filename: str


class ExtractionBlock(BaseModel):
    source: str
    prompt: str


class ExtractCompareRequest(BaseModel):
    blocks: List[ExtractionBlock]
    validation_prompt: str


# =========================================================
# Health Routes
# =========================================================

@app.get("/")
def home():
    return {
        "message": "RAG Chat API Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "backend": "running",
        "version": "1.0.0"
    }


# =========================================================
# Upload Documents
# =========================================================

@app.post("/upload")
async def upload_document(files: List[UploadFile] = File(...)):

    all_docs = []
    saved_files = []

    try:
        for file in files:

            filename = os.path.basename(file.filename)
            ext = Path(filename).suffix.lower()

            # Validate extension
            if ext not in ALLOWED_EXT:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid file type for {filename}. Allowed: PDF, DOCX, TXT"
                )

            contents = await file.read()

            # Validate size
            if len(contents) > MAX_SIZE:
                raise HTTPException(
                    status_code=400,
                    detail=f"{filename} exceeds maximum size of 10MB"
                )

            # Save file
            file_path = UPLOAD_FOLDER / filename

            with open(file_path, "wb") as buffer:
                buffer.write(contents)

            logger.info(f"Saved file: {filename}")

            # Load and process document
            docs = load_document(str(file_path))

            if docs:
                all_docs.extend(docs)

            saved_files.append(filename)

        if not all_docs:
            raise HTTPException(
                status_code=400,
                detail="No valid document chunks created from uploaded files"
            )

        # Create vector store
        create_vector_store(all_docs)

        logger.info("Vector store updated successfully")

        return {
            "message": "Files uploaded successfully",
            "saved_files": saved_files,
            "chunks_created": len(all_docs),
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.exception("Upload failed")
        raise HTTPException(
            status_code=500,
            detail=f"Upload error: {str(e)}"
        )


# =========================================================
# Delete Document
# =========================================================

@app.post("/delete")
async def delete_document(request: DeleteRequest):

    try:
        filename = request.filename
        file_path = UPLOAD_FOLDER / filename

        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        file_path.unlink()

        logger.info(f"Deleted file: {filename}")

        rebuild_vector_store_from_uploads()

        return {
            "message": f"{filename} deleted successfully"
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.exception("Delete failed")
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting document: {str(e)}"
        )


# =========================================================
# Get Uploaded Documents
# =========================================================

@app.get("/documents")
def get_documents():

    try:

        if DOCS_FILE.exists():

            with open(DOCS_FILE, "rb") as f:
                existing = pickle.load(f)

            documents = []

            for item in existing:

                if isinstance(item, dict):

                    source = item.get("metadata", {}).get("source")

                    if source and source not in documents:
                        documents.append(source)

            return {
                "documents": documents
            }

    except Exception:
        logger.exception("Failed reading vectorstore documents")

    # fallback
    files = sorted(os.listdir(UPLOAD_FOLDER))

    return {
        "documents": files
    }


# =========================================================
# Ask Questions
# =========================================================

@app.post("/ask")
async def ask(request: AskRequest):

    try:

        question = request.question.strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty"
            )

        chat_id = request.chat_id or "default"

        logger.info(f"Processing question for chat_id={chat_id}: {question[:100]}...")

        answer = ask_question(
            question,
            chat_id=chat_id
        )

        # ask_question may return either a string (legacy) or an object
        payload = answer
        if isinstance(payload, str):
            answer_text = payload
        elif isinstance(payload, dict):
            answer_text = payload.get("answer", "")
        else:
            answer_text = str(payload) if payload else ""


        logger.info(f"Successfully answered question for chat_id={chat_id}")

        payload_dict = payload if isinstance(payload, dict) else {}
        return {
            "question": question,
            "answer": answer_text,
            "chat_id": chat_id,
            "related": payload_dict.get("related"),
        }



    except RuntimeError as e:
        logger.warning(f"RuntimeError during question answering: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        try:
            chat_id = request.chat_id or "default"
        except:
            chat_id = "unknown"
        
        logger.exception(f"Unexpected error during question answering for chat_id={chat_id}: {str(e)}")

        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )


# =========================================================
# Summary Endpoint
# =========================================================

@app.get("/summary")
def summary():

    try:

        result = summarize_documents()
        
        # Ensure result is a string to avoid serialization issues
        if not isinstance(result, str):
            result = str(result) if result else ""

        return {
            "summary": result
        }

    except RuntimeError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        logger.exception("Summary generation failed")

        raise HTTPException(
            status_code=500,
            detail=f"Error generating summary: {str(e)}"
        )


# =========================================================
# Compare Documents
# =========================================================

@app.get("/compare")
def compare():

    try:

        result = compare_documents()
        
        # Ensure result is a string to avoid serialization issues
        if not isinstance(result, str):
            result = str(result) if result else ""

        return {
            "comparison": result
        }

    except RuntimeError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        logger.exception("Comparison failed")

        raise HTTPException(
            status_code=500,
            detail=f"Error comparing documents: {str(e)}"
        )


# =========================================================
# Extraction + Comparison
# =========================================================

@app.post("/extract_compare")
async def extract_compare(request: ExtractCompareRequest):

    try:

        result = extract_and_compare(
            [block.dict() for block in request.blocks],
            request.validation_prompt
        )

        return result

    except RuntimeError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        logger.exception("Extraction comparison failed")

        raise HTTPException(
            status_code=500,
            detail=f"Error extracting and comparing documents: {str(e)}"
        )