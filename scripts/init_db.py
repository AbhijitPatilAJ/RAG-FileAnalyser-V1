"""
scripts/init_db.py — Creates all database tables in MySQL.

Run this ONCE before starting the server for the first time:
    python scripts/init_db.py

Safe to run again — it will not drop existing tables.
"""

import sys
import os
# Force UTF-8 output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from pathlib import Path

# Add project root to path so we can import backend modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import engine, Base
from backend.models import RawDocument, DocChunk, Incident, IngestLog  # noqa: F401 — needed for Base.metadata
from backend import config


def init_database():
    print("=" * 60)
    print("FileAnalyser RAG — Database Initialisation")
    print("=" * 60)
    print(f"\nConnecting to: {config.MYSQL_URL.split('@')[-1]}")  # Hide password in output

    # Validate config
    warnings = config.validate()
    if warnings:
        print("\n[!] WARNINGS:")
        for w in warnings:
            print(f"   - {w}")
        print()

    try:
        # Test connection
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("[OK] Database connection successful\n")

        # Create all tables (IF NOT EXISTS — safe to run multiple times)
        Base.metadata.create_all(bind=engine)

        print("[OK] Tables created successfully:")
        print("   - raw_documents  : uploaded file metadata")
        print("   - doc_chunks     : text chunks with embeddings")
        print("   - incidents      : structured incident records")
        print("   - ingest_log     : audit trail for ingestion operations")

        print("\n" + "=" * 60)
        print("[OK] Database initialisation complete!")
        print("\nNext steps:")
        print("  1. python data/generate_pdfs.py   <- Create sample PDFs")
        print("  2. uvicorn backend.main:app --reload  <- Start the server")
        print("  3. Open http://localhost:8000 in your browser")
        print("=" * 60)

    except Exception as e:
        print(f"\n[ERROR] Database initialisation failed!")
        print(f"\nError: {e}")
        print("\n[HELP] Troubleshooting:")
        print("  1. Make sure MySQL is running")
        print("     -> Windows: Open 'Services' and start 'MySQL80' (or your version)")
        print("  2. Check your MYSQL_URL in .env:")
        print(f"     Current: {config.MYSQL_URL}")
        print("  3. Make sure the database exists:")
        print("     -> Open MySQL Workbench or command prompt and run:")
        print("     -> CREATE DATABASE IF NOT EXISTS fileanalyser;")
        print("  4. Check your username and password are correct")
        sys.exit(1)


if __name__ == "__main__":
    init_database()
