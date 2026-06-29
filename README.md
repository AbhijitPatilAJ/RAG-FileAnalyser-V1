# 📁 FileAnalyser RAG — AI-Powered Document Q&A System

> Answer questions that need **both** structured database facts **and** unstructured PDF evidence — with traceable citations, confidence scores, and safe refusals.

---

## 🚀 Quick Start (5 Steps)

> **New to coding? No problem!** Follow [PREREQUISITES.md](PREREQUISITES.md) first — it covers everything from installing Python to running your first query.

```
Step 1 → Install Python, MySQL, and dependencies  (see PREREQUISITES.md)
Step 2 → Copy .env.example to .env and fill in your keys
Step 3 → python scripts/init_db.py          (create database tables)
Step 4 → python data/generate_pdfs.py       (create sample PDF documents)
Step 5 → uvicorn backend.main:app --reload  (start the server)
```

Then open **http://localhost:8000** in your browser. That's it! ✅

---

## 🎯 What This Does

| Feature | Description |
|---|---|
| 📄 PDF Ingest | Upload policy/handbook PDFs → auto-chunked + embedded |
| 📊 CSV Ingest | Upload incident data → stored in structured MySQL table |
| 🔍 Vector Search | Find relevant document chunks using semantic similarity |
| 🤖 RAG Q&A | Ask questions → get answers with PDF citations + SQL data |
| 🛡️ Safe Refusals | Blocks PII requests and security bypass attempts |
| 📋 CRUD | Create/Read/Update/Delete incident records via UI |

---

## 🎬 Demo Question

```
"What is the target acknowledgement time for sev-1 per policy,
and did we meet it last week? Provide the policy citation and metric."
```

**What you'll see:**
1. SQL query executed + result (avg/median ack time in minutes)
2. Top retrieved document chunks with similarity scores
3. Final answer with citations and confidence score
4. Source: exact PDF page + paragraph reference

---

## 🏗️ Project Structure

```
FileAnalyserRag/
├── README.md              ← You are here
├── PREREQUISITES.md       ← A-to-Z setup guide
├── SKILLS.md              ← Tech skills reference
├── OBJECTIVES.md          ← Goals & success criteria
├── REQUIREMENTS.md        ← Full requirements doc
├── .env.example           ← Config template (copy → .env)
├── requirements.txt       ← Python packages
│
├── data/                  ← Sample datasets
│   ├── Incident_Management_Policy.pdf
│   ├── Support_Handbook.pdf
│   ├── incidents.csv
│   ├── domain_lexicon.json
│   ├── eval_set.json
│   └── README.txt
│
├── backend/               ← FastAPI application
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── pipeline/          ← Data ingestion
│   ├── retrieval/         ← Vector + SQL search
│   ├── rag/               ← Answer generation
│   └── routers/           ← API endpoints
│
├── frontend/              ← Web UI
│   ├── index.html
│   ├── style.css
│   └── app.js
│
└── scripts/
    └── init_db.py         ← Database setup script
```

---

## 🔗 API Endpoints (Swagger UI)

Visit **http://localhost:8000/docs** for interactive API documentation.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/ingest/pdf` | Upload a PDF file |
| POST | `/ingest/csv` | Upload incident CSV |
| GET | `/search?q=...` | Vector search |
| POST | `/ask` | RAG Q&A |
| GET/POST/PUT/DELETE | `/incidents` | Incident CRUD |
| GET | `/health` | Server health check |

---

## ⚙️ Configuration

All settings live in `.env` (copy from `.env.example`):

```env
GEMINI_API_KEY=your-key-here
MYSQL_URL=mysql+pymysql://root:password@localhost:3306/fileanalyser
```

See [.env.example](.env.example) for all options.

---

## 📖 Learn More

- [PREREQUISITES.md](PREREQUISITES.md) — Complete setup guide (beginner friendly)
- [OBJECTIVES.md](OBJECTIVES.md) — What this project achieves
- [REQUIREMENTS.md](REQUIREMENTS.md) — Technical specification
- [SKILLS.md](SKILLS.md) — Technologies used and what you'll learn
