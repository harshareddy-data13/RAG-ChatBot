import sys
from pathlib import Path

# Ensure backend modules can be imported
backend_dir = Path(__file__).parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from hybrid_search import hybrid_search
from llm import get_llm


MAX_CONTEXT_CHARS = 12000


def summarize_documents():

    docs = hybrid_search(
        "Summarize the document",
        top_k=3
    )

    if not docs:
        return "I could not find this information in the uploaded documents."

    content_parts = []

    current_size = 0

    for doc in docs:

        text = doc.page_content.strip()

        if not text:
            continue

        remaining = MAX_CONTEXT_CHARS - current_size

        if remaining <= 0:
            break

        text = text[:remaining]

        content_parts.append(text)

        current_size += len(text)

    content = "\n\n".join(content_parts)

    prompt = f"""
Summarize the following document content using ONLY the provided context.

Provide:
1. Main topic
2. Key points
3. Important insights

Keep the summary concise and clear.

Content:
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