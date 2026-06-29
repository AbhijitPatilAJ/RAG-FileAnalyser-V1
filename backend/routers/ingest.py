"""
routers/ingest.py — Endpoints for uploading and ingesting PDF and CSV files.
"""

from datetime import datetime
from typing import List

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import IngestLog
from backend.pipeline.pdf_ingestor import ingest_pdf
from backend.pipeline.csv_ingestor import ingest_csv
from backend.pipeline.embedder import embed_document_chunks
from backend.schemas import IngestPDFResponse, IngestCSVResponse, IngestLogEntry

router = APIRouter()

# Allowed file types
_ALLOWED_PDF = {"application/pdf", "application/x-pdf"}
_ALLOWED_CSV = {"text/csv", "application/csv", "text/plain", "application/octet-stream"}
_MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


@router.post("/pdf", response_model=IngestPDFResponse, summary="Upload and ingest a PDF document")
async def ingest_pdf_endpoint(
    file: UploadFile = File(..., description="PDF file to upload"),
    db: Session = Depends(get_db),
):
    """
    Upload a PDF file. The system will:
    1. Extract text from all pages
    2. Split into chunks with overlap
    3. Generate embeddings using Google Gemini
    4. Store everything in MySQL for retrieval

    **Tip**: Upload both `Incident_Management_Policy.pdf` and `Support_Handbook.pdf`
    before running the demo question.
    """
    # Validate file extension
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted (.pdf extension required)")

    # Read file content
    content = await file.read()

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    if len(content) > _MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail=f"File too large. Maximum size is 50MB")

    try:
        # Step 1: Ingest PDF (extract + chunk)
        result = ingest_pdf(content, file.filename, db)

        # Step 2: Generate and store embeddings
        embedded_count = embed_document_chunks(result["doc_id"], db)
        result["embedded"] = embedded_count > 0

        return IngestPDFResponse(
            doc_id=result["doc_id"],
            filename=result["filename"],
            pages=result["pages"],
            chunks_created=result["chunks_created"],
            embedded=result["embedded"],
            status="done",
            message=f"Successfully ingested {result['pages']} pages, created {result['chunks_created']} chunks, embedded {embedded_count}.",
        )

    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/csv", response_model=IngestCSVResponse, summary="Upload and import an incidents CSV")
async def ingest_csv_endpoint(
    file: UploadFile = File(..., description="CSV file to upload"),
    db: Session = Depends(get_db),
):
    """
    Upload a CSV file of incidents. Expected columns:
    `id, created_at, severity, title, ack_time_mins, resolve_time_mins, on_call_engineer, status`

    The `severity` and `title` columns are required. All others are optional.
    Severity must be one of: SEV-1, SEV-2, SEV-3, SEV-4.
    """
    if not (file.filename.lower().endswith(".csv")):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted (.csv extension required)")

    content = await file.read()

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    try:
        result = ingest_csv(content, file.filename, db)
        return IngestCSVResponse(
            filename=result["filename"],
            rows_imported=result["rows_imported"],
            rows_skipped=result["rows_skipped"],
            errors=result["errors"][:10],  # Return first 10 errors
            status="done",
        )
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status", response_model=List[IngestLogEntry], summary="Get ingest history")
def ingest_status(
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """
    Returns the history of all ingestion operations, newest first.
    Use this to check if your files were processed successfully.
    """
    logs = (
        db.query(IngestLog)
        .order_by(IngestLog.started_at.desc())
        .limit(limit)
        .all()
    )
    return logs
