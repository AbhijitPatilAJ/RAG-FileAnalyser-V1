"""
config.py — Centralised application configuration.

All settings are read from the .env file (or environment variables).
To change any setting: edit .env and restart the server. No code changes needed.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the project root (two levels up from this file)
_PROJECT_ROOT = Path(__file__).parent.parent
load_dotenv(_PROJECT_ROOT / ".env")


# ─── Google Gemini (LLM answer generation only) ───────────────────────────────
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
LLM_MODEL: str = os.getenv("LLM_MODEL", "gemini-1.5-flash")

# ─── Local HuggingFace Embeddings (free, no API needed) ───────────────────────
# Uses sentence-transformers locally — no cost, no rate limits, no API key required.
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# ─── MySQL Database ────────────────────────────────────────────────────────────
MYSQL_URL: str = os.getenv(
    "MYSQL_URL",
    "mysql+pymysql://root:password@localhost:3306/fileanalyser"
)

# ─── Text Chunking ─────────────────────────────────────────────────────────────
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "100"))

# ─── Retrieval ─────────────────────────────────────────────────────────────────
TOP_K: int = int(os.getenv("TOP_K", "5"))

# ─── Server ───────────────────────────────────────────────────────────────────
HOST: str = os.getenv("HOST", "0.0.0.0")
PORT: int = int(os.getenv("PORT", "8000"))

# ─── Paths ────────────────────────────────────────────────────────────────────
DATA_DIR: Path = _PROJECT_ROOT / os.getenv("DATA_DIR", "data")
LEXICON_PATH: Path = _PROJECT_ROOT / os.getenv("LEXICON_PATH", "data/domain_lexicon.json")


def validate():
    """Called at startup to warn about missing critical config."""
    errors = []
    if not GEMINI_API_KEY:
        errors.append("GEMINI_API_KEY is not set in .env")
    if "password" in MYSQL_URL and MYSQL_URL == "mysql+pymysql://root:password@localhost:3306/fileanalyser":
        errors.append("MYSQL_URL still has the default placeholder — update .env with your real password")
    return errors
