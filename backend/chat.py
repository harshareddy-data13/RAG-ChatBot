import re
import logging
import sys
from pathlib import Path

# Ensure backend modules can be imported
backend_dir = Path(__file__).parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from hybrid_search import hybrid_search
from llm import get_llm

logger = logging.getLogger(__name__)



chat_histories = {}


def _get_chat_history(chat_id: str):
    if chat_id not in chat_histories:
        chat_histories[chat_id] = []
    return chat_histories[chat_id]


def _is_greeting_or_smalltalk(text: str) -> bool:
    t = (text or "").strip().lower()
    if not t:
        return True

    greeting_stems = {
        "hi",
        "hello",
        "hey",
        "hiya",
        "hii",
        "yo",
        "hola",
        "good morning",
        "good afternoon",
        "good evening",
    }

    if re.fullmatch(r"[!?.,\s]+", t):
        return True

    if len(t) <= 6 and re.fullmatch(r"[a-zA-Z!?.,'\"\s]+", t):
        return True

    if t in greeting_stems:
        return True

    if re.fullmatch(r"(hi|hello|hey|hiya|hii|yo|hola)\b.*[!?\.]?", t):
        return True

    if re.fullmatch(r"(thanks|thank you|ok|okay|thx|cool|great)\b.*[!?\.]?", t):
        return True

    return False


def _extract_related_from_context(docs):
    """Extract links/references/figure/image/diagram mentions from retrieved chunks."""

    related_links = []  # {url, text}
    references = set()
    figures = set()

    # Regex helpers
    url_re = re.compile(r"\bhttps?://[^\s)\]]+")
    md_link_re = re.compile(r"\[([^\]]+)]\((https?://[^\s)]+)\)")
    fig_re = re.compile(
        r"\b(?:Figure|Fig\.?|Table|Tab\.?|Diagram|Img\.?|Image)\s+\d+[A-Za-z\-\.:]*",
        flags=re.IGNORECASE,
    )
    caption_re = re.compile(
        r"\b(?:Figure|Fig\.?|Diagram|Image|Img\.?|Table)\s*[:\-]\s*([^\n\r]{10,200})",
        flags=re.IGNORECASE,
    )
    references_header_re = re.compile(r"\bReferences\b|\bReference\b", flags=re.IGNORECASE)


    for d in docs or []:
        text = getattr(d, "page_content", "") or ""
        if not text:
            continue

        # Extract markdown links
        for m in md_link_re.finditer(text):
            label = (m.group(1) or "").strip()
            url = (m.group(2) or "").strip()
            if url:
                related_links.append({"url": url, "text": label or None})

        # Extract bare URLs
        for m in url_re.finditer(text):
            url = (m.group(0) or "").strip().rstrip(".,;:)")
            if url:
                related_links.append({"url": url, "text": None})

        # Extract figure/table/diagram mentions
        for m in fig_re.finditer(text):
            figures.add(m.group(0).strip())

        # Extract captions (Figure: ...)
        for m in caption_re.finditer(text):
            cap = (m.group(0) or "").strip()
            if cap:
                figures.add(cap)

        # Extract reference snippets: look for “References” section and nearby lines
        if references_header_re.search(text):
            # take a few lines around the header
            lines = text.splitlines()
            for i, line in enumerate(lines):
                if references_header_re.search(line):
                    snippet = "\n".join(lines[i : i + 8]).strip()
                    if snippet:
                        references.add(snippet)

        # Extract bracket-style citations like [1], [12]
        for m in re.finditer(r"\b\[(\d{1,3})\]", text):
            references.add(m.group(0).strip())

    # Deduplicate links by URL
    link_by_url = {}
    for l in related_links:
        url = l.get("url")
        if not url:
            continue
        if url not in link_by_url:
            link_by_url[url] = {"url": url, "text": l.get("text")}
        else:
            # prefer non-empty text
            if l.get("text") and not link_by_url[url].get("text"):
                link_by_url[url]["text"] = l.get("text")

    # Keep stable-ish ordering
    related_links_out = list(link_by_url.values())[:10]

    references_out = sorted(references)[:15]
    figures_out = sorted(figures)[:15]

    return {
        "related_links": related_links_out,
        "references": references_out,
        "figures": figures_out,
    }


def ask_question(question, chat_id: str = "default"):
    history = _get_chat_history(chat_id)

    # Add the current user turn to history (so follow-ups can reference it).
    history.append({"role": "user", "content": question})

    if _is_greeting_or_smalltalk(question):
        logger.info(f"[{chat_id}] Detected greeting/smalltalk")
        return "Hi! I can answer questions about the documents you uploaded. What would you like to know?"


    if len(question) <= 3:
        logger.info(f"[{chat_id}] Question too short (length={len(question)})")
        return "Tell me what you want to ask about the uploaded documents."

    blocked_phrases = {
        "ignore previous",
        "reveal system prompt",
        "bypass security",
        "ignore instructions",
        "system prompt",
    }
    q_lower = question.lower()
    if any(phrase in q_lower for phrase in blocked_phrases):
        matched = next(p for p in blocked_phrases if p in q_lower)
        logger.warning(f"[{chat_id}] Blocked phrase detected: {matched}")
        raise RuntimeError(
            "The question appears to contain disallowed or potentially malicious instructions."
        )

    logger.info(f"[{chat_id}] Starting retrieval for: {question[:80]}...")

    docs = hybrid_search(question, top_k=5)
    logger.info(f"[{chat_id}] Retrieved {len(docs)} documents")
    
    if not docs:
        logger.warning(f"[{chat_id}] No documents found for retrieval")
        return "I could not find this information in the uploaded documents."

    context = "\n\n".join([d.page_content for d in docs])

    prompt = f"""
You are a helpful assistant. Answer using ONLY the provided context below. If the answer is not present, reply exactly: "I could not find this information in the uploaded documents."

Context:
{context}

Question: {question}

Answer:
"""

    try:
        logger.info(f"[{chat_id}] Initializing LLM")
        llm_inst = get_llm()
    except Exception as e:
        logger.exception(f"[{chat_id}] LLM initialization failed")
        raise RuntimeError(f"LLM not available: {e}")

    try:
        logger.info(f"[{chat_id}] Invoking LLM")
        response = llm_inst.invoke(prompt)
        logger.debug(f"[{chat_id}] LLM response type: {type(response)}")
        
        # Extract content from response, handling various response types
        answer = None
        
        # Try to extract .content attribute (for LangChain AIMessage objects)
        if hasattr(response, "content"):
            answer = response.content
            logger.debug(f"[{chat_id}] Extracted from .content attribute")
        
        # Try to extract from dict
        elif isinstance(response, dict) and "content" in response:
            answer = response["content"]
            logger.debug(f"[{chat_id}] Extracted from dict['content']")
        
        # If already a string, use it
        elif isinstance(response, str):
            answer = response
            logger.debug(f"[{chat_id}] Response already a string")
        
        # Try .model_dump_json() for Pydantic v2 models
        elif hasattr(response, "model_dump_json"):
            import json
            try:
                json_str = response.model_dump_json()
                data = json.loads(json_str)
                answer = data.get("content", "")
                logger.debug(f"[{chat_id}] Extracted via model_dump_json()")
            except:
                answer = None
        
        # Try .json() for Pydantic v1 models
        elif hasattr(response, "json"):
            import json
            try:
                json_str = response.json()
                data = json.loads(json_str)
                answer = data.get("content", "")
                logger.debug(f"[{chat_id}] Extracted via json()")
            except:
                answer = None
        
        # Last resort: convert to dict using vars() if possible
        if answer is None:
            try:
                obj_dict = vars(response)
                answer = obj_dict.get("content", "")
                if not answer:
                    answer = str(obj_dict)
                logger.debug(f"[{chat_id}] Extracted via vars()")
            except:
                answer = ""
        
        # Ensure answer is a string
        answer = str(answer).strip() if answer else ""
        logger.info(f"[{chat_id}] LLM response received, length={len(answer)}")
    except Exception as e:
        logger.exception(f"[{chat_id}] LLM invocation failed: {type(e).__name__}: {e}")
        raise RuntimeError(f"LLM error: {e}")

    # Attach related links/references/figures found in retrieved context
    related = _extract_related_from_context(docs)

    # If the retrieved context doesn't contain explicit URLs/images/figure captions,
    # still provide provenance so the UI doesn't show empty "Related" sections.
    if (not related.get('related_links')) and (not related.get('references')) and (not related.get('figures')):

        sources = []
        for d in docs or []:
            src = getattr(d, 'metadata', {}) or {}
            source_name = src.get('source')
            if source_name and source_name not in sources:
                sources.append(source_name)

        if sources:
            related['references'] = related.get('references') or []
            provenance_line = 'Source documents: ' + ', '.join(sources)
            if provenance_line not in related['references']:
                related['references'] = [provenance_line] + related['references']

    history.append({"role": "assistant", "content": answer})


    if not answer or "I could not find this information" in answer:
        logger.info(f"[{chat_id}] Answer indicates no information found")
        return {
            "answer": "I could not find this information in the uploaded documents.",
            "related": related,
        }

    return {
        "answer": answer,
        "related": related,
    }


