import sys
from pathlib import Path

# Ensure backend modules can be imported
backend_dir = Path(__file__).parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from llm import get_llm
from vectorstore import get_saved_documents


def _build_document_context(chunks, max_chars: int = 12000):
    context_parts = []
    total = 0
    for chunk in chunks:
        text = chunk.get("text", "").strip()
        if not text:
            continue
        if total + len(text) > max_chars:
            break
        context_parts.append(text)
        total += len(text)
    return "\n\n".join(context_parts)


def extract_from_document(source: str, prompt: str):
    docs = [
        item
        for item in get_saved_documents()
        if item.get("metadata", {}).get("source") == source
    ]

    if not docs:
        raise RuntimeError(f"Document '{source}' not found in the uploaded documents.")

    content = _build_document_context(docs)
    if not content:
        raise RuntimeError(f"Document '{source}' has no retrievable content.")

    extraction_prompt = f"""
You are an information extraction assistant. Use ONLY the provided document content below to answer the extraction prompt. Do not invent facts or use outside knowledge.

Document source: {source}

Extraction prompt:
{prompt}

Document content:
{content}

Answer:
"""

    llm_inst = get_llm()
    response = llm_inst.invoke(extraction_prompt)
    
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


def extract_and_compare(blocks, validation_prompt: str):
    if not blocks:
        raise RuntimeError("At least one extraction block is required.")

    extracted_results = []
    for block in blocks:
        source = block.get("source")
        prompt_text = block.get("prompt", "").strip()

        if not source or not prompt_text:
            raise RuntimeError(
                "Each extraction block requires a source document and an extraction prompt."
            )

        extracted_result = extract_from_document(source, prompt_text)
        extracted_results.append(
            {
                "source": source,
                "prompt": prompt_text,
                "result": extracted_result,
            }
        )

    combined = "\n\n".join(
        [
            f"Document: {item['source']}\nExtraction prompt: {item['prompt']}\nExtracted result:\n{item['result']}"
            for item in extracted_results
        ]
    )

    compare_prompt = f"""
You are a comparison assistant. Use ONLY the extracted results below and the validation prompt. Do not add information from outside these extracts.

Validation prompt:
{validation_prompt}

Extracted results:
{combined}

Comparison:
"""

    llm_inst = get_llm()
    response = llm_inst.invoke(compare_prompt)
    
    # Extract content from response, handling various response types
    if hasattr(response, "content"):
        comparison = response.content
    elif isinstance(response, dict) and "content" in response:
        comparison = response["content"]
    elif isinstance(response, str):
        comparison = response
    else:
        comparison = str(response) if response else ""
    
    return {"extractions": extracted_results, "comparison": str(comparison).strip() if comparison else ""}

