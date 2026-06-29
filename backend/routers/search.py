"""
routers/search.py — Vector search + chunk listing endpoints.
"""

from fastapi import APIRouter, Query, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from backend.database import get_db
from backend.models import DocChunk
from backend.retrieval.vector_search import vector_search
from backend.rag.lexicon import normalize_query
from backend.schemas import SearchResponse, ChunkResult
from backend import config

router = APIRouter()


@router.get("", response_model=SearchResponse, summary="Semantic vector search over document chunks")
def search(
    q: str = Query(..., min_length=2, description="Your search query"),
    top_k: int = Query(default=5, ge=1, le=20, description="Number of results to return"),
    db: Session = Depends(get_db),
):
    """
    Search for the most relevant document chunks using semantic similarity (cosine similarity).

    This endpoint:
    1. Normalises the query using the domain lexicon
    2. Embeds the query using a local HuggingFace model (all-MiniLM-L6-v2 — free, no API needed)
    3. Computes cosine similarity against all stored chunk embeddings
    4. Returns the top-K most similar chunks with scores

    **Try it**: `?q=sev-1+acknowledgement+time&top_k=5`

    Scores range from 0.0 (no match) to 1.0 (perfect match).
    """
    normalized = normalize_query(q)

    try:
        results = vector_search(normalized, db, top_k=top_k)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}. Make sure documents have been uploaded and embedded."
        )

    return SearchResponse(
        query=q,
        normalized_query=normalized,
        top_k=top_k,
        results=results,
    )


class ChunksListResponse:
    """Internal helper — not a Pydantic model, just for type hints."""
    pass


from pydantic import BaseModel

class ChunksPage(BaseModel):
    """Paginated list of all stored chunks."""
    total: int
    limit: int
    offset: int
    sources: List[str]          # Distinct source filenames for filtering
    items: List[ChunkResult]


@router.get("/list", response_model=ChunksPage, summary="List all stored document chunks")
def list_chunks(
    limit: int = Query(default=20, ge=1, le=100, description="Chunks per page"),
    offset: int = Query(default=0, ge=0, description="Pagination offset"),
    source: Optional[str] = Query(default=None, description="Filter by filename"),
    db: Session = Depends(get_db),
):
    """
    Returns all stored text chunks with pagination.
    Use this to browse the Knowledge Base after uploading documents.

    - `limit` / `offset` for pagination
    - `source` to filter by a specific document filename
    """
    query = db.query(DocChunk)

    if source:
        query = query.filter(DocChunk.source == source)

    total = query.count()

    rows = (
        query
        .order_by(DocChunk.doc_id.asc(), DocChunk.page.asc(), DocChunk.para_index.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    # Distinct sources for the filter dropdown
    sources = [
        r[0] for r in db.query(DocChunk.source).distinct().order_by(DocChunk.source).all()
    ]

    items = [
        ChunkResult(
            chunk_id=row.id,
            source=row.source,
            page=row.page,
            para_index=row.para_index,
            text=row.text,
            score=0.0,  # No relevance score for plain listing
        )
        for row in rows
    ]

    return ChunksPage(total=total, limit=limit, offset=offset, sources=sources, items=items)
