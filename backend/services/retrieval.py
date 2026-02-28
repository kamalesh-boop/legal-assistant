"""
Algorithm 2 – Semantic Retrieval

Steps:
1. Embed the query (normalized vector).
2. FAISS search for top_k nearest neighbors (L2 distance).
3. Map L2 distances to a similarity score (e.g. 1 / (1 + distance)).
4. Filter: keep only results with similarity >= SIMILARITY_THRESHOLD.
5. Return list of { document, similarity_score }.
"""
import numpy as np

from config import (
    FALLBACK_SIMILARITY_THRESHOLD,
    FALLBACK_TOP_K,
    SIMILARITY_THRESHOLD,
    TOP_K,
)

from .embeddings import encode_text


def l2_distance_to_similarity(distance: float) -> float:
    """
    Convert L2 distance to a similarity score in [0, 1].
    For L2-normalized vectors, smaller distance = more similar.
    Use 1 / (1 + distance) so that 0 distance -> 1.0, large distance -> ~0.
    """
    return 1.0 / (1.0 + float(distance))


def search(
    query: str,
    model,
    faiss_index,
    documents: list[dict],
    top_k: int = TOP_K,
    similarity_threshold: float = SIMILARITY_THRESHOLD,
) -> list[dict]:
    """
    Semantic retrieval: embed query, search FAISS, rank and filter by similarity.

    Args:
        query: User query string (should be preprocessed).
        model: SentenceTransformer model for encoding.
        faiss_index: faiss.IndexFlatL2 index (same order as documents).
        documents: List of legal document dicts (id, act, section, content).
        top_k: Maximum number of documents to retrieve.
        similarity_threshold: Minimum similarity to include (0.6 default).

    Returns:
        List of dicts: { "document": doc, "similarity_score": float }.
    """
    # Step 1: Embed query (normalized)
    query_vec = encode_text(model, query)
    query_vec = np.asarray(query_vec, dtype=np.float32)
    if query_vec.ndim == 1:
        query_vec = query_vec.reshape(1, -1)

    # Step 2: FAISS search
    k = min(top_k, faiss_index.ntotal) if faiss_index.ntotal > 0 else 0
    if k == 0:
        return []

    distances, indices = faiss_index.search(query_vec, k)
    distances = distances[0]
    indices = indices[0]

    # Step 3 & 4: Map to similarity and filter
    results = []
    for idx, dist in zip(indices, distances):
        if idx < 0 or idx >= len(documents):
            continue
        sim = l2_distance_to_similarity(float(dist))
        if sim >= similarity_threshold:
            results.append({
                "document": documents[idx],
                "similarity_score": round(sim, 4),
            })

    # Fallback: if nothing passed the threshold, return top candidates with lower threshold
    # so short/vague queries (e.g. "what is act mean?") still get some context and sources
    if not results and faiss_index.ntotal > 0:
        fallback_k = min(FALLBACK_TOP_K, faiss_index.ntotal)
        distances, indices = faiss_index.search(query_vec, fallback_k)
        distances = distances[0]
        indices = indices[0]
        for idx, dist in zip(indices, distances):
            if idx < 0 or idx >= len(documents):
                continue
            sim = l2_distance_to_similarity(float(dist))
            if sim >= FALLBACK_SIMILARITY_THRESHOLD:
                results.append({
                    "document": documents[idx],
                    "similarity_score": round(sim, 4),
                })

    return results
