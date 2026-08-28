from collections import defaultdict
import sys
from pathlib import Path

# Ensure backend modules can be imported
backend_dir = Path(__file__).parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from config import DOCS_FILE
from hybrid_search import hybrid_search
from llm import get_llm
from vectorstore import get_saved_documents


MAX_CONTEXT_CHARS = 12000
MAX_CHUNKS_PER_DOC = 3


def compare_documents():

    docs = []

    if DOCS_FILE.exists():

        try:

            existing = get_saved_documents()

            sources = sorted({
                item.get("metadata", {}).get("source", "unknown")
                for item in existing
            })

            sources = [s for s in sources if s]

            all_chunks_by_source = {}

            for src in sources:

                # Reduced top_k
                per_src_docs = hybrid_search(
                    f"Document source: {src} Compare documents",
                    top_k=MAX_CHUNKS_PER_DOC,
                )

                per_src_docs = [
                    d for d in per_src_docs
                    if getattr(d, "metadata", {}).get("source") == src
                ]

                if not per_src_docs:
                    per_src_docs = hybrid_search(src, top_k=2)

                all_chunks_by_source[src] = per_src_docs

            for _, chunks in all_chunks_by_source.items():
                docs.extend(chunks)

        except Exception:

            docs = hybrid_search(
                "Compare documents",
                top_k=3
            )

    else:

        docs = hybrid_search(
            "Compare documents",
            top_k=3
        )

    if not docs:
        return "I could not find this information in the uploaded documents."

    grouped = defaultdict(list)

    for d in docs:

        src = None

        if hasattr(d, "metadata") and isinstance(d.metadata, dict):
            src = d.metadata.get("source") or d.metadata.get("source_file")

        if not src:
            src = "unknown"

        text = d.page_content.strip()

        if text:
            grouped[src].append(text[:2000])  # limit chunk size

    structured = []

    current_size = 0

    for src, chunks in grouped.items():

        header = f"\n--- Document: {src}\n"

        body = "\n".join(chunks)

        section = header + body + "\n"

        remaining = MAX_CONTEXT_CHARS - current_size

        if remaining <= 0:
            break

        section = section[:remaining]

        structured.append(section)

        current_size += len(section)

    content = "\n".join(structured)

    prompt = f"""
Compare the uploaded documents using ONLY the provided content.

Provide:
1. Key similarities
2. Key differences
3. Important insights

Keep the response concise and structured.

Documents:
{content}

Answer:
"""

    llm_inst = get_llm()

    response = llm_inst.invoke(prompt)
    
    # Extract content from response, handling various response types
    if hasattr(response, "content"):
        result = response.content
    elif isinstance(response, dict) and "content" in response:
        result = response["content"]
    elif isinstance(response, str):
        result = response
    else:
        result = str(response) if response else ""
    
    return str(result).strip() if result else ""