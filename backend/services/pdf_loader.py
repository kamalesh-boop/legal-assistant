"""
Load PDF files from the configured data directory and return document chunks
matching the legal document schema: id, act, section, content.
"""
import logging
from pathlib import Path

from config import PDF_DATA_DIR

logger = logging.getLogger(__name__)

# Chunk size in words when splitting long pages (optional fallback)
CHUNK_WORDS = 500
CHUNK_OVERLAP_WORDS = 50


def _extract_text_from_pdf(path: Path) -> list[tuple[int, str]]:
    """
    Extract text from a PDF file, one entry per page (page_num, text).
    Returns empty list on error; logs and does not raise.
    """
    try:
        import fitz
    except ImportError:
        logger.warning("PyMuPDF (fitz) not installed; PDF loading skipped.")
        return []
    try:
        doc = fitz.open(path)
        pages = []
        for i in range(len(doc)):
            page = doc[i]
            text = page.get_text()
            if isinstance(text, bytes):
                text = text.decode("utf-8", errors="replace")
            text = (text or "").strip()
            if text:
                pages.append((i + 1, text))
        doc.close()
        return pages
    except Exception as e:
        logger.warning("Skipping PDF %s: %s", path, e)
        return []


def _chunk_text(text: str, max_words: int = CHUNK_WORDS, overlap: int = CHUNK_OVERLAP_WORDS) -> list[str]:
    """Split text into chunks of roughly max_words with overlap. Returns list of strings."""
    words = text.split()
    if len(words) <= max_words:
        return [text] if text else []
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start = end - overlap if end < len(words) else len(words)
    return chunks


def load_pdf_documents(start_id: int = 1) -> list[dict]:
    """
    Scan PDF_DATA_DIR for .pdf files (including subdirectories), extract text,
    and return a list of document dicts with keys: id, act, section, content.
    act = filename without extension; section = "Page N" or "Page N, Part M".
    Unreadable or corrupt PDFs are logged and skipped.

    Args:
        start_id: First id to assign (use max(JSON doc ids) + 1 when merging).

    Returns:
        List of dicts compatible with encode_documents and the RAG pipeline.
    """
    pdf_dir = Path(PDF_DATA_DIR)
    if not pdf_dir.is_dir():
        return []

    next_id = start_id
    documents = []
    pdf_files = sorted(pdf_dir.rglob("*.pdf"))

    for path in pdf_files:
        act_name = path.stem
        pages = _extract_text_from_pdf(path)
        for page_num, text in pages:
            # Optionally split very long pages into smaller chunks
            if len(text.split()) > CHUNK_WORDS * 2:
                for part_idx, chunk in enumerate(_chunk_text(text), start=1):
                    section = f"Page {page_num}, Part {part_idx}"
                    documents.append({
                        "id": next_id,
                        "act": act_name,
                        "section": section,
                        "content": chunk,
                    })
                    next_id += 1
            else:
                section = f"Page {page_num}"
                documents.append({
                    "id": next_id,
                    "act": act_name,
                    "section": section,
                    "content": text,
                })
                next_id += 1

    return documents
