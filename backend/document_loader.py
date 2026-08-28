import os

from langchain_community.document_loaders import Docx2txtLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

SUPPORTED_EXT = {".pdf", ".docx", ".txt"}


def load_document(file_path: str):
    if file_path.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    elif file_path.endswith(".txt"):
        loader = TextLoader(file_path)
    elif file_path.endswith(".docx"):
        loader = Docx2txtLoader(file_path)
    else:
        raise ValueError("Unsupported file format")

    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )

    docs = splitter.split_documents(documents)

    # Attach source filename metadata to each chunk for grouping
    source_name = os.path.basename(file_path)
    for d in docs:
        try:
            if hasattr(d, "metadata") and isinstance(d.metadata, dict):
                d.metadata["source"] = source_name
            else:
                d.metadata = {"source": source_name}
        except Exception:
            pass

    return docs

