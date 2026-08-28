import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing in .env file")

# Supported file extensions
SUPPORTED_EXT = {".pdf", ".docx", ".txt"}

# Directories
VECTORSTORE_DIR = BASE_DIR / "vectorstore"
UPLOADS_DIR = BASE_DIR / "uploads"

# Create directories automatically if not exist
VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# Files
BM25_FILE = VECTORSTORE_DIR / "bm25.pkl"
DOCS_FILE = VECTORSTORE_DIR / "documents.pkl"

