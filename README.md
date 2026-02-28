# AI Legal Assistant

A conversational legal assistant that answers questions using only your documents and legal database. Supports follow-up questions: each reply stays grounded in retrieved context (JSON + PDFs) and uses the conversation history so you can ask things like “What about bail?” after “When can police arrest without a warrant?”

## Features

- **RAG (Retrieval-Augmented Generation):** Answers are based on retrieved legal context, not general knowledge.
- **Conversation:** Ask follow-up questions; the assistant uses the current question and prior Q&A.
- **Sources & confidence:** Each reply shows which acts/sections were used and a confidence score.
- **Documents:** Uses `legal_docs.json` (Indian Constitution, IPC, Contract Act, etc.) and optional PDFs in `backend/data/pdfs`.

## Project structure

```
legal-ai/
├── backend/          # FastAPI + RAG (FAISS, SentenceTransformer, Ollama)
├── frontend/         # React + Vite chat UI
└── README.md
```

## Requirements

- **Python 3.10+** (backend)
- **Node.js 18+** (frontend)
- **Ollama** with a model (e.g. `mistral`) for local LLM

## Quick start

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

- API: http://localhost:8000  
- Docs: http://localhost:8000/docs  

### 2. Ollama

```bash
ollama serve
ollama pull mistral
```

Set `OLLAMA_MODEL` in the environment if you use a different model.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

- App: http://localhost:5173  

## Configuration (backend)

| Variable           | Default              | Description                    |
|--------------------|----------------------|--------------------------------|
| `OLLAMA_BASE_URL`  | `http://localhost:11434` | Ollama API base URL       |
| `OLLAMA_MODEL`     | `mistral`           | Model name                     |
| `PDF_DATA_DIR`     | `backend/data/pdfs` | Directory for PDFs to index    |

Place PDFs in `backend/data/pdfs` and restart the backend to include them in the index.

## API

- **POST /ask**  
  - Body: `{ "query": "your question", "history": [{ "query": "...", "answer": "..." }, ...] }`  
  - `history` is optional; use it for follow-up questions.  
  - Response: `{ "answer": "...", "sources": [...], "confidence_score": 0.0–1.0 }`

- **GET /health**  
  - Returns `{ "status": "ok" }`.

## License

Use and modify as needed for your project.
