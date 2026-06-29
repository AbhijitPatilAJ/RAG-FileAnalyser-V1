"""
schemas.py — Pydantic v2 request/response models.

These define the shape of JSON data going in and out of the API.
FastAPI uses these for automatic validation and Swagger documentation.
"""

from datetime import datetime
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field


# ══════════════════════════════════════════════════════════════════════════════
# INCIDENTS
# ══════════════════════════════════════════════════════════════════════════════

class IncidentCreate(BaseModel):
    """Schema for creating a new incident."""
    severity: str = Field(..., pattern="^SEV-[1-4]$", description="SEV-1, SEV-2, SEV-3, or SEV-4")
    title: str = Field(..., min_length=3, max_length=500, description="Short incident description")
    ack_time_mins: Optional[float] = Field(None, ge=0, description="Minutes to acknowledgement")
    resolve_time_mins: Optional[float] = Field(None, ge=0, description="Minutes to resolution")
    on_call_engineer: Optional[str] = Field(None, max_length=100)
    status: str = Field("OPEN", pattern="^(OPEN|RESOLVED|CLOSED)$")


class IncidentUpdate(BaseModel):
    """Schema for updating an existing incident (all fields optional)."""
    severity: Optional[str] = Field(None, pattern="^SEV-[1-4]$")
    title: Optional[str] = Field(None, min_length=3, max_length=500)
    ack_time_mins: Optional[float] = Field(None, ge=0)
    resolve_time_mins: Optional[float] = Field(None, ge=0)
    on_call_engineer: Optional[str] = Field(None, max_length=100)
    status: Optional[str] = Field(None, pattern="^(OPEN|RESOLVED|CLOSED)$")


class IncidentResponse(BaseModel):
    """Schema for returning an incident in API responses."""
    id: int
    created_at: datetime
    severity: str
    title: str
    ack_time_mins: Optional[float]
    resolve_time_mins: Optional[float]
    on_call_engineer: Optional[str]
    status: str

    model_config = {"from_attributes": True}


class IncidentListResponse(BaseModel):
    """Paginated list of incidents."""
    total: int
    limit: int
    offset: int
    items: List[IncidentResponse]


# ══════════════════════════════════════════════════════════════════════════════
# INGEST
# ══════════════════════════════════════════════════════════════════════════════

class IngestPDFResponse(BaseModel):
    """Returned after successfully ingesting a PDF."""
    doc_id: int
    filename: str
    pages: int
    chunks_created: int
    embedded: bool
    status: str
    message: str


class IngestCSVResponse(BaseModel):
    """Returned after successfully ingesting a CSV."""
    filename: str
    rows_imported: int
    rows_skipped: int
    errors: List[str]
    status: str


class IngestLogEntry(BaseModel):
    """Single entry from the ingest audit log."""
    id: int
    filename: str
    file_type: str
    status: str
    chunks_created: int
    rows_imported: int
    error_message: Optional[str]
    started_at: datetime
    completed_at: Optional[datetime]

    model_config = {"from_attributes": True}


# ══════════════════════════════════════════════════════════════════════════════
# SEARCH
# ══════════════════════════════════════════════════════════════════════════════

class ChunkResult(BaseModel):
    """A single retrieved document chunk with similarity score."""
    chunk_id: int
    source: str
    page: int
    para_index: int
    text: str
    score: float = Field(..., ge=0.0, le=1.0, description="Cosine similarity score")


class SearchResponse(BaseModel):
    """Response from the vector search endpoint."""
    query: str
    normalized_query: str
    top_k: int
    results: List[ChunkResult]


# ══════════════════════════════════════════════════════════════════════════════
# ASK (RAG)
# ══════════════════════════════════════════════════════════════════════════════

class Citation(BaseModel):
    """A single citation linking to a source document chunk."""
    source: str
    page: int
    para_index: int
    excerpt: str
    score: float


class SQLContext(BaseModel):
    """The SQL query executed and its result."""
    executed: bool
    query: Optional[str] = None
    params: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    error: Optional[str] = None


class AskRequest(BaseModel):
    """Request body for the /ask endpoint."""
    question: str = Field(..., min_length=3, max_length=1000, description="Your question")


class AskResponse(BaseModel):
    """Full response from the RAG pipeline."""
    question: str
    normalized_question: str
    refused: bool
    refusal_reason: Optional[str] = None
    answer: Optional[str] = None
    confidence: Optional[int] = Field(None, ge=0, le=100, description="0–100 confidence score")
    citations: List[Citation] = []
    sql_context: Optional[SQLContext] = None
    retrieved_chunks: List[ChunkResult] = []
    model_used: Optional[str] = None


# ══════════════════════════════════════════════════════════════════════════════
# HEALTH
# ══════════════════════════════════════════════════════════════════════════════

class HealthResponse(BaseModel):
    """Server health check response."""
    status: str
    database: str
    gemini: str
    version: str = "1.0.0"
    config_warnings: List[str] = []
