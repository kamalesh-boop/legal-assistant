"""
Algorithm 3 – RAG Generation

Steps:
1. Build context string from retrieved docs (act – section: content).
2. Fill prompt template with context and user query.
3. Call Ollama POST /api/generate with temperature and max_tokens.
4. Parse response and return generated text; on failure return safe fallback.
"""
import httpx

from config import (
    OLLAMA_BASE_URL,
    OLLAMA_MAX_TOKENS,
    OLLAMA_MODEL,
    OLLAMA_TEMPERATURE,
)

RAG_PROMPT_TEMPLATE = """You are a legal assistant. You must answer ONLY using the provided legal context below. Do not use general knowledge.
In this context, "act" means a law or legislation (e.g. Indian Penal Code, Contract Act). Cite the act and section from the context when relevant.
If the answer is not in the context, say: "No relevant legal information found."
{conversation_block}

Legal context:
{retrieved_docs}

Current question:
{user_query}
"""

FALLBACK_ANSWER = "No relevant legal information found."
SERVICE_UNAVAILABLE = "Service temporarily unavailable. Please ensure Ollama is running."


def build_context(retrieved: list[dict]) -> str:
    """Build context string from list of { document, similarity_score }."""
    if not retrieved:
        return "(No relevant documents found.)"
    parts = []
    for item in retrieved:
        doc = item.get("document", {})
        act = doc.get("act", "")
        section = doc.get("section", "")
        content = doc.get("content", "")
        parts.append(f"{act} – {section}: {content}")
    return "\n\n".join(parts)


def _format_conversation(history: list[dict]) -> str:
    """Format conversation history for the prompt."""
    if not history:
        return ""
    lines = ["Previous conversation (for context only; answer the current question from the legal context above):"]
    for turn in history[-10:]:  # cap at last 10 turns
        q = (turn.get("query") or "").strip()
        a = (turn.get("answer") or "").strip()
        if q or a:
            lines.append(f"User: {q}")
            lines.append(f"Assistant: {a}")
    if len(lines) == 1:
        return ""
    return "\n".join(lines) + "\n\n"


def build_prompt(
    retrieved_docs: list[dict], user_query: str, history: list[dict] | None = None
) -> str:
    """Fill the RAG prompt template; include conversation history if provided."""
    context = build_context(retrieved_docs)
    conversation_block = _format_conversation(history or [])
    if conversation_block:
        conversation_block = conversation_block + "\n"
    return RAG_PROMPT_TEMPLATE.format(
        conversation_block=conversation_block,
        retrieved_docs=context,
        user_query=user_query,
    ).strip()


def generate(prompt: str) -> str:
    """
    Call Ollama /api/generate and return the generated text.
    On HTTP/connection error returns a safe fallback message.
    """
    url = f"{OLLAMA_BASE_URL.rstrip('/')}/api/generate"
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": OLLAMA_TEMPERATURE,
            "num_predict": OLLAMA_MAX_TOKENS,
        },
    }
    try:
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return (data.get("response") or "").strip() or FALLBACK_ANSWER
    except (httpx.HTTPError, httpx.TimeoutException, Exception) as e:
        # Log in production; return safe message to user
        return SERVICE_UNAVAILABLE
