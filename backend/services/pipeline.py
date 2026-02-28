"""
Pipeline orchestrator: preprocess → embed → retrieve → build prompt → generate → response.
Uses dependency injection for model, FAISS index, documents, and generator.
"""
from . import generator, preprocess, retrieval
from .embeddings import encode_text


def run(
    query: str,
    model,
    faiss_index,
    documents: list[dict],
    history: list[dict] | None = None,
) -> dict:
    """
    Run the full RAG pipeline. Supports follow-up questions via history.

    Args:
        query: Raw user query (current question).
        model: SentenceTransformer model.
        faiss_index: FAISS index (same order as documents).
        documents: List of legal document dicts.
        history: Optional list of {"query": str, "answer": str} for conversation context.

    Returns:
        { "answer": str, "sources": list, "confidence_score": float }.
        sources: list of { "act", "section", "similarity_score" }.
    """
    # Preprocess
    cleaned = preprocess.preprocess_query(query)

    # Retrieve on current query only (keeps answers grounded in retrieved context)
    retrieved = retrieval.search(cleaned, model, faiss_index, documents)

    # Build prompt with optional conversation history
    prompt = generator.build_prompt(retrieved, cleaned, history=history or [])
    answer = generator.generate(prompt)

    # Confidence: mean of top similarity scores, or 0 if no sources
    if retrieved:
        confidence = sum(
            r["similarity_score"] for r in retrieved
        ) / len(retrieved)
    else:
        confidence = 0.0

    # Sources for response (act, section, similarity_score)
    sources = [
        {
            "act": r["document"].get("act", ""),
            "section": r["document"].get("section", ""),
            "similarity_score": r["similarity_score"],
        }
        for r in retrieved
    ]

    return {
        "answer": answer,
        "sources": sources,
        "confidence_score": round(confidence, 4),
    }
