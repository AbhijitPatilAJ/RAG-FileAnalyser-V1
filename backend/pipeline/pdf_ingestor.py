"""
pdf_ingestor.py — Extracts text from PDF files and stores chunks in MySQL.

How it works:
1. Opens the PDF with PyMuPDF (fitz)
2. Extracts text page by page
3. Splits each page into paragraphs
4. Applies chunk size limits with overlap
5. Stores raw document record + all chunks in MySQL
"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

import fitz  # PyMuPDF

from sqlalchemy.orm import Session
from backend.models import RawDocument, DocChunk, IngestLog
from backend import config


def _split_into_chunks(text: str, chunk_size: int, overlap: int) -> List[Dict[str, Any]]:
    """
    Split a long text into overlapping chunks.

    Returns a list of dicts: {text, char_start, char_end}
    """
    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        chunk_text = text[start:end].strip()
        if chunk_text:
            chunks.append({
                "text": chunk_text,
                "char_start": start,
                "char_end": end,
            })
        if end >= text_len:
            break
        start = end - overlap  # Move back by overlap for next chunk

    return chunks


def ingest_pdf(file_bytes: bytes, filename: str, db: Session) -> Dict[str, Any]:
    """
    Ingest a PDF file:
    1. Parse pages and extract paragraphs
    2. Chunk text with overlap
    3. Store in MySQL

    Returns a summary dict with doc_id, page count, chunk count.
    """
    log = IngestLog(
        filename=filename,
        file_type="pdf",
        status="processing",
        started_at=datetime.utcnow(),
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    try:
        # Open PDF from bytes
        doc_pdf = fitz.open(stream=file_bytes, filetype="pdf")
        page_count = len(doc_pdf)

        # Create raw document record
        raw_doc = RawDocument(
            filename=filename,
            file_type="pdf",
            file_size_bytes=len(file_bytes),
            page_count=page_count,
            status="processing",
        )
        db.add(raw_doc)
        db.commit()
        db.refresh(raw_doc)

        # Extract and chunk text
        all_chunks = []
        chunk_size = config.CHUNK_SIZE
        overlap = config.CHUNK_OVERLAP

        for page_num in range(page_count):
            page = doc_pdf[page_num]
            page_text = page.get_text("text")

            if not page_text.strip():
                continue  # Skip blank pages

            # Split page into paragraphs first
            paragraphs = [p.strip() for p in page_text.split("\n\n") if p.strip()]

            # Then chunk each paragraph
            para_idx = 0
            for para in paragraphs:
                if len(para) <= chunk_size:
                    # Short paragraph → store as single chunk
                    all_chunks.append({
                        "source": filename,
                        "page": page_num + 1,
                        "para_index": para_idx,
                        "char_start": 0,
                        "char_end": len(para),
                        "text": para,
                    })
                    para_idx += 1
                else:
                    # Long paragraph → split into overlapping sub-chunks
                    sub_chunks = _split_into_chunks(para, chunk_size, overlap)
                    for sc in sub_chunks:
                        all_chunks.append({
                            "source": filename,
                            "page": page_num + 1,
                            "para_index": para_idx,
                            "char_start": sc["char_start"],
                            "char_end": sc["char_end"],
                            "text": sc["text"],
                        })
                        para_idx += 1

        # Store chunks in database
        db_chunks = []
        for chunk_data in all_chunks:
            db_chunk = DocChunk(
                doc_id=raw_doc.id,
                source=chunk_data["source"],
                page=chunk_data["page"],
                para_index=chunk_data["para_index"],
                char_start=chunk_data["char_start"],
                char_end=chunk_data["char_end"],
                text=chunk_data["text"],
                embedding=None,  # Will be set by embedder.py
                created_at=datetime.utcnow(),
            )
            db.add(db_chunk)
            db_chunks.append(db_chunk)

        # Update document status
        raw_doc.status = "done"
        log.status = "success"
        log.chunks_created = len(all_chunks)
        log.completed_at = datetime.utcnow()
        db.commit()

        doc_pdf.close()

        return {
            "doc_id": raw_doc.id,
            "filename": filename,
            "pages": page_count,
            "chunks_created": len(all_chunks),
            "status": "done",
        }

    except Exception as e:
        log.status = "error"
        log.error_message = str(e)
        log.completed_at = datetime.utcnow()
        db.commit()
        raise RuntimeError(f"PDF ingestion failed: {e}") from e
