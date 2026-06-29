# 🎓 SKILLS.md — Technologies, Skills & What You'll Learn

## Overview
This project is a full-stack AI application. Below is every technology used, why it was chosen, and what skill you develop by working with it.

---

## 🐍 Python (Core Language)
- **Version**: 3.10+
- **Used for**: Backend API, data pipeline, ML/AI integration
- **Skills developed**: Async programming, type hints, virtual environments, package management
- **Key files**: All `backend/` files

---

## ⚡ FastAPI (Web Framework)
- **Why chosen**: Automatically generates interactive Swagger/OpenAPI docs; supports async; very fast
- **Skills developed**: REST API design, dependency injection, middleware, file upload handling, CORS
- **Key files**: `backend/main.py`, `backend/routers/*.py`
- **Swagger UI**: http://localhost:8000/docs

---

## 🗄️ MySQL (Relational + Vector Store)
- **Why chosen**: User already has it installed; MySQL 8+ supports JSON columns for embedding storage
- **Used for**:
  - Structured incident records
  - Raw document storage
  - Text chunks with embeddings (JSON float arrays)
  - Ingest audit log
- **Skills developed**: SQL queries, ORM mapping, connection pooling, JSON column queries
- **Key files**: `backend/database.py`, `backend/models.py`, `scripts/init_db.py`

---

## 🧬 SQLAlchemy (ORM)
- **Why chosen**: Pythonic database access; supports multiple DB backends; handles migrations
- **Skills developed**: ORM models, relationships, session management, query building
- **Key files**: `backend/database.py`, `backend/models.py`

---

## 🤖 Google Gemini API (LLM + Embeddings)
- **Models used**:
  - `models/text-embedding-004` → converts text to 768-dim vectors
  - `gemini-1.5-flash` → generates answers from context
- **Why chosen**: User has Google Pro API key; consistent API for both embeddings and generation
- **Skills developed**: Prompt engineering, embedding-based retrieval, structured output prompting
- **Key files**: `backend/pipeline/embedder.py`, `backend/rag/answer_chain.py`
- **Configurable**: Change model names in `.env` without touching code

---

## 📐 NumPy (Vector Math)
- **Why chosen**: Cosine similarity computed in Python since MySQL doesn't have native vector ops on all versions
- **Skills developed**: Linear algebra basics, vector operations, similarity metrics
- **Key files**: `backend/retrieval/vector_search.py`

---

## 📄 PyMuPDF / fitz (PDF Parsing)
- **Why chosen**: Fast, accurate; extracts text with page numbers; pure Python
- **Skills developed**: Document processing, text chunking strategies, metadata extraction
- **Key files**: `backend/pipeline/pdf_ingestor.py`

---

## 🐼 pandas (Data Processing)
- **Why chosen**: Simple CSV reading, type validation, data cleaning
- **Skills developed**: DataFrame operations, type coercion, data validation
- **Key files**: `backend/pipeline/csv_ingestor.py`

---

## 📦 Pydantic v2 (Data Validation)
- **Why chosen**: FastAPI's native validation library; auto-generates JSON schemas
- **Skills developed**: Schema design, data validation, serialization
- **Key files**: `backend/schemas.py`

---

## 🌐 HTML/CSS/JavaScript (Frontend)
- **Why chosen**: No build step; runs in any browser; maximum transparency
- **Skills developed**: Fetch API, DOM manipulation, responsive design, dark mode, glassmorphism
- **Key files**: `frontend/index.html`, `frontend/style.css`, `frontend/app.js`

---

## 📊 ReportLab (PDF Generation)
- **Why chosen**: Creates realistic PDF documents from Python; no external dependencies
- **Used for**: Generating sample policy and handbook PDFs for demo
- **Key files**: `data/generate_pdfs.py`

---

## 🔑 python-dotenv (Config Management)
- **Why chosen**: Loads `.env` files so secrets are never hardcoded
- **Skills developed**: 12-factor app config, environment separation
- **Key files**: `backend/config.py`, `.env.example`

---

## 🛡️ Safety & RAG Concepts

| Concept | Implementation |
|---|---|
| Query Normalisation | Alias replacement via `domain_lexicon.json` |
| Safe Refusals | Regex blocklist in `backend/rag/safety.py` |
| Retrieval-Augmented Generation | SQL context + vector chunks → LLM prompt |
| Citation Tracing | Each chunk carries source/page/paragraph metadata |
| Confidence Scoring | LLM asked to self-report confidence 0–100% |

---

## 📈 Skills Checklist

After completing this project, you will have hands-on experience with:

- [ ] Building REST APIs with FastAPI
- [ ] Designing relational database schemas
- [ ] Parsing and chunking PDF documents
- [ ] Generating and storing text embeddings
- [ ] Implementing cosine similarity search
- [ ] Building a RAG pipeline (retrieval + generation)
- [ ] Prompt engineering for structured LLM output
- [ ] Frontend development with fetch API
- [ ] Secure configuration management
- [ ] Writing a refusal/safety guard
- [ ] End-to-end data pipeline design
