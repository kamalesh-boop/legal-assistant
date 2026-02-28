"""
Embedding module for semantic search.

Embedding: text → 384-d vector, L2-normalized for FAISS IndexFlatL2.
Uses SentenceTransformer("all-MiniLM-L6-v2") and normalizes vectors before storage/search.
"""
import numpy as np
from sentence_transformers import SentenceTransformer

from config import EMBEDDING_DIM, EMBEDDING_MODEL_NAME


def get_embedding_model():
    """Load and return the SentenceTransformer model (singleton pattern at app level)."""
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def encode_text(model: SentenceTransformer, text: str) -> np.ndarray:
    """
    Encode a single text into a 384-d L2-normalized vector.

    Args:
        model: Loaded SentenceTransformer model.
        text: Input text.

    Returns:
        1D numpy array of shape (384,) and unit L2 norm.
    """
    vec = model.encode(text, normalize_embeddings=True)
    if isinstance(vec, np.ndarray) and vec.ndim == 2:
        vec = vec[0]
    vec = np.asarray(vec, dtype=np.float32)
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec = vec / norm
    return vec


def encode_documents(
    model: SentenceTransformer, documents: list[dict]
) -> np.ndarray:
    """
    Encode all documents into a matrix of L2-normalized vectors.
    Each document is represented as act + section + content for embedding.

    Args:
        model: Loaded SentenceTransformer model.
        documents: List of dicts with keys act, section, content.

    Returns:
        2D numpy array of shape (n_docs, 384), float32, L2-normalized per row.
    """
    texts = []
    for doc in documents:
        parts = [
            doc.get("act", ""),
            doc.get("section", ""),
            doc.get("content", ""),
        ]
        text = " ".join(str(p) for p in parts if p)
        texts.append(text or " ")
    embeddings = model.encode(texts, normalize_embeddings=True)
    embeddings = np.asarray(embeddings, dtype=np.float32)
    if embeddings.ndim == 1:
        embeddings = embeddings.reshape(1, -1)
    # Ensure L2-normalized
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    embeddings = embeddings / norms
    return embeddings


def build_faiss_index(embeddings: np.ndarray):
    """
    Build a FAISS IndexFlatL2 index from a matrix of embeddings.
    Index position i corresponds to document list index i.

    Args:
        embeddings: Shape (n, 384), float32, L2-normalized.

    Returns:
        faiss.IndexFlatL2 instance.
    """
    import faiss

    n, d = embeddings.shape
    index = faiss.IndexFlatL2(d)
    index.add(embeddings)
    return index
