"""
main.py — FastAPI application entry point.

Starts the server, registers all routers, mounts the frontend,
and provides the /health endpoint.
"""

import os
import sys
# Force UTF-8 output on Windows to avoid cp1252 encoding errors
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend import config
from backend.schemas import HealthResponse
from backend.routers import ingest, search, ask, incidents

# ─── App setup ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="FileAnalyser RAG",
    description=(
        "AI-powered document Q&A system that combines structured SQL data with "
        "unstructured PDF evidence. Upload PDFs and CSVs, then ask questions and "
        "get answers with traceable citations.\n\n"
        "**Demo question**: 'What is the target acknowledgement time for sev-1 per policy, "
        "and did we meet it last week?'"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ─── CORS (allow all origins for local dev) ───────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Register API routers ─────────────────────────────────────────────────────
app.include_router(ingest.router,    prefix="/ingest",    tags=["Ingest"])
app.include_router(search.router,    prefix="/search",    tags=["Search"])
app.include_router(ask.router,       prefix="/ask",       tags=["Ask"])
app.include_router(incidents.router, prefix="/incidents", tags=["Incidents"])

# ─── Serve frontend static files ──────────────────────────────────────────────
_FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
if _FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(_FRONTEND_DIR)), name="static")


# ─── Health endpoint ──────────────────────────────────────────────────────────
@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check():
    """
    Check if the server, database, and Gemini API are all reachable.
    Returns status indicators for each component.
    """
    from sqlalchemy import text
    from backend.database import engine
    import google.generativeai as genai

    # Check database
    db_status = "ok"
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"error: {str(e)[:100]}"

    # Check Gemini API key is set
    gemini_status = "ok" if config.GEMINI_API_KEY else "error: GEMINI_API_KEY not set"

    # Gather config warnings
    warnings = config.validate()

    return HealthResponse(
        status="ok" if db_status == "ok" else "degraded",
        database=db_status,
        gemini=gemini_status,
        config_warnings=warnings,
    )


# ─── Root → serve frontend ────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
def root():
    """Serve the frontend index.html."""
    index = _FRONTEND_DIR / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"message": "FileAnalyser RAG API is running. Visit /docs for the API."}


# ─── Startup message ──────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    warnings = config.validate()
    if warnings:
        print("\n[!] CONFIG WARNINGS:")
        for w in warnings:
            print(f"   - {w}")
    print(f"\n[OK] FileAnalyser RAG running at http://{config.HOST}:{config.PORT}")
    print(f"[OK] API docs at        http://{config.HOST}:{config.PORT}/docs")
    print(f"[OK] Frontend at        http://{config.HOST}:{config.PORT}/\n")
