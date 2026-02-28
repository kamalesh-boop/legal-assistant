"""
Configuration constants for the AI Legal Assistant backend.
"""
import os
from pathlib import Path

# Query validation
MAX_QUERY_LENGTH = 500

# Embedding model (384-dimensional output)
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

# Retrieval
TOP_K = 8
SIMILARITY_THRESHOLD = 0.44
# Used when primary search returns no results (e.g. short or vague queries)
FALLBACK_SIMILARITY_THRESHOLD = 0.32
FALLBACK_TOP_K = 5

# Ollama (local LLM)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
OLLAMA_TEMPERATURE = 0.2
OLLAMA_MAX_TOKENS = 500

# Paths (relative to backend directory)
BACKEND_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BACKEND_DIR / "database"
LEGAL_DOCS_PATH = DATABASE_DIR / "legal_docs.json"
VECTOR_STORE_PATH = DATABASE_DIR / "vector_store.faiss"
# PDF data directory (env PDF_DATA_DIR overrides; value must be an absolute path)
_default_pdf_dir = BACKEND_DIR / "data" / "pdfs"
PDF_DATA_DIR = Path(os.getenv("PDF_DATA_DIR", str(_default_pdf_dir)))

# Prompt injection blocklist (input sanitization)
PROMPT_INJECTION_BLOCKLIST = [
    "ignore previous instructions",
    "ignore all previous",
    "disregard instructions",
    "forget everything",
    "you are now",
    "pretend you are",
    "act as if",
]
