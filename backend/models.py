"""
models.py — SQLAlchemy ORM models (database table definitions).

Each class here maps to one table in MySQL.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text,
    ForeignKey, Enum, Boolean
)
from sqlalchemy.orm import relationship
from backend.database import Base


# ─── raw_documents ────────────────────────────────────────────────────────────
class RawDocument(Base):
    """Stores metadata about each uploaded file."""
    __tablename__ = "raw_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(10), nullable=False)          # "pdf" or "csv"
    file_size_bytes = Column(Integer)
    page_count = Column(Integer)                            # For PDFs
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="pending")          # pending/processing/done/error
    error_message = Column(Text)

    # Relationship: one document → many chunks
    chunks = relationship("DocChunk", back_populates="document", cascade="all, delete-orphan")


# ─── doc_chunks ───────────────────────────────────────────────────────────────
class DocChunk(Base):
    """Stores text chunks extracted from documents, along with their embeddings."""
    __tablename__ = "doc_chunks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    doc_id = Column(Integer, ForeignKey("raw_documents.id"), nullable=False)
    source = Column(String(255), nullable=False)            # Original filename
    page = Column(Integer, default=1)                       # Page number (1-indexed)
    para_index = Column(Integer, default=0)                 # Paragraph index within page
    char_start = Column(Integer)                            # Character start in full text
    char_end = Column(Integer)                              # Character end in full text
    text = Column(Text(length=65535), nullable=False)       # Chunk text
    embedding = Column(Text(length=16777215))               # JSON float array (768 dims)
    embedded_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship back to document
    document = relationship("RawDocument", back_populates="chunks")


# ─── incidents ────────────────────────────────────────────────────────────────
class Incident(Base):
    """Stores structured incident records (imported from CSV or created via API)."""
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    severity = Column(
        Enum("SEV-1", "SEV-2", "SEV-3", "SEV-4"),
        nullable=False
    )
    title = Column(String(500), nullable=False)
    ack_time_mins = Column(Float)                           # NULL = not yet acknowledged
    resolve_time_mins = Column(Float)                       # NULL = not yet resolved
    on_call_engineer = Column(String(100))
    status = Column(
        Enum("OPEN", "RESOLVED", "CLOSED"),
        default="OPEN"
    )
    imported_from = Column(String(255))                     # Tracks source file if imported


# ─── ingest_log ───────────────────────────────────────────────────────────────
class IngestLog(Base):
    """Audit trail for all data ingestion operations."""
    __tablename__ = "ingest_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(10))
    status = Column(String(20))                             # success/error
    chunks_created = Column(Integer, default=0)
    rows_imported = Column(Integer, default=0)
    error_message = Column(Text)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
