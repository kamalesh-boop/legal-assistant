"""
FastAPI application for AI Legal Assistant.

Algorithm 1 – Query Processing: validate length and content, preprocess, then pass to pipeline.
"""
import json
from contextlib import asynccontextmanager

import faiss
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from config import (
    LEGAL_DOCS_PATH,
    MAX_QUERY_LENGTH,
    VECTOR_STORE_PATH,
)
from services.embeddings import (
    build_faiss_index,
    encode_documents,
    get_embedding_model,
)
from services.pdf_loader import load_pdf_documents
from services.pipeline import run as pipeline_run


# --- Request/Response models ---
class ChatTurn(BaseModel):
    """One user question and its assistant answer (for follow-up context)."""
    query: str
    answer: str


class AskRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=MAX_QUERY_LENGTH)
    history: list[ChatTurn] = Field(default_factory=list, max_length=20)


class AskResponse(BaseModel):
    answer: str
    sources: list
    confidence_score: float


# --- App state ---
def load_documents():
    """Load legal documents from JSON."""
    with open(LEGAL_DOCS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_and_save_index(documents, model):
    """Build FAISS index from documents and save to disk. Always overwrites."""
    embeddings = encode_documents(model, documents)
    index = build_faiss_index(embeddings)
    VECTOR_STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(VECTOR_STORE_PATH))
    return index


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model, documents (JSON + PDFs), and FAISS index once at startup."""
    model = get_embedding_model()
    json_docs = load_documents()
    start_id = max((d.get("id") or 0) for d in json_docs) + 1 if json_docs else 1
    pdf_docs = load_pdf_documents(start_id=start_id)
    documents = json_docs + pdf_docs
    index = build_and_save_index(documents, model)
    app.state.model = model
    app.state.documents = documents
    app.state.faiss_index = index
    yield
    # Shutdown: nothing to clean up


app = FastAPI(
    title="AI Legal Assistant",
    lifespan=lifespan,
)

# CORS for Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    """
    Process a legal query: validate, preprocess, run RAG pipeline, return answer and sources.
    """
    try:
        history = [{"query": t.query, "answer": t.answer} for t in request.history]
        result = pipeline_run(
            query=request.query,
            model=app.state.model,
            faiss_index=app.state.faiss_index,
            documents=app.state.documents,
            history=history,
        )
        return AskResponse(
            answer=result["answer"],
            sources=result["sources"],
            confidence_score=result["confidence_score"],
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your query.",
        )


@app.get("/health")
def health():
    """Health check."""
    return {"status": "ok"}
