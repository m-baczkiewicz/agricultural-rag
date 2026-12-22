# 🌾 Agricultural RAG Assistant

A fully local Retrieval-Augmented Generation (RAG) system that answers questions based **only** on your own Markdown documents — no cloud APIs, no data leaving your machine. Built for agricultural and geospatial technical documentation, where answers must be grounded in source material and cite where they came from.

## ✨ Features

- **Grounded answers** — a strict prompt forces the model to reply "I don't know" instead of hallucinating when the documents don't contain the answer
- **Source citations** — every answer lists the source files with similarity scores
- **100% local & private** — LLM runs via Ollama, embeddings via HuggingFace, vectors in your own PostgreSQL
- **Chat UI** — React frontend with Markdown rendering and a typing indicator
- **CLI mode** — ask questions straight from the terminal with `query.py`

## 🏗️ Architecture

```
Markdown docs (./dane)
        │  ingestion.py — MarkdownNodeParser chunking
        ▼
BGE-M3 embeddings (1024-dim)
        │
        ▼
PostgreSQL + pgvector  ──►  FastAPI (/ask)  ──►  React chat UI
        ▲                        │
        └── top-4 retrieval ─────┴──►  Qwen 2.5 Coder 7B (Ollama)
```

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn, LlamaIndex |
| Vector database | PostgreSQL + `pgvector` (Docker) |
| LLM | `qwen2.5-coder:7b` via Ollama (local) |
| Embeddings | `BAAI/bge-m3` via HuggingFace |
| Frontend | React, Vite, react-markdown |

## 📁 Project Structure

```
agricultural-rag/
├── ingestion.py        # Index Markdown documents into pgvector
├── query.py            # CLI question-answering
├── api.py              # FastAPI backend (POST /ask)
├── docker-compose.yml  # PostgreSQL + pgvector
├── requirements.txt    # Python dependencies
├── .env.example        # Configuration template
├── dane/               # Your documents (git-ignored, not in repo)
└── frontend/           # React + Vite chat UI
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10+, Node.js 18+, Docker
- [Ollama](https://ollama.com) with the model pulled: `ollama pull qwen2.5-coder:7b`

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env and set a strong POSTGRES_PASSWORD / PG_PASS
```

### 2. Start the vector database

```bash
docker compose up -d
```

### 3. Install backend dependencies and index your documents

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
mkdir -p dane   # put your .md files here
python ingestion.py
```

### 4. Run the API and frontend

```bash
uvicorn api:app --reload          # http://localhost:8000
cd frontend && npm install && npm run dev   # http://localhost:5173
```

Or skip the UI and use the CLI: `python query.py`

## 🔌 API

`POST /ask`

```json
{ "question": "How do I generate a field mask?" }
```

```json
{
  "answer": "...",
  "sources": [{ "file_name": "guide.md", "score": 0.812 }]
}
```

## 🔒 Privacy & Security

Documents (`dane/`), `.env` and virtual environments are git-ignored. All inference happens locally, so sensitive documentation never leaves your machine.
