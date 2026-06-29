"""
embedder.py — Generates embeddings for text chunks using SentenceTransformers (local HuggingFace).
"""

import json
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session

from backend.models import DocChunk
from backend import config

# Lazy load SentenceTransformer to avoid slow startups when not needed
_model = None


def get_embedding_model():
    """
    Load SentenceTransformer model lazily.
    """
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        # Loads config.EMBEDDING_MODEL (which is e.g. "all-MiniLM-L6-v2")
        _model = SentenceTransformer(config.EMBEDDING_MODEL)
    return _model


def embed_text(text: str) -> List[float]:
    """
    Embed a single text string using a local SentenceTransformer model.
    """
    model = get_embedding_model()
    embedding = model.encode(text)
    return embedding.tolist()


def embed_query(query: str) -> List[float]:
    """
    Embed a user query.
    """
    model = get_embedding_model()
    embedding = model.encode(query)
    return embedding.tolist()


def embed_document_chunks(doc_id: int, db: Session) -> int:
    """
    Embed all unembedded chunks for a given document using local sentence-transformers.
    """
    chunks = (
        db.query(DocChunk)
        .filter(DocChunk.doc_id == doc_id, DocChunk.embedding == None)
        .all()
    )

    if not chunks:
        return 0

    texts = [chunk.text for chunk in chunks]
    model = get_embedding_model()
    embeddings = model.encode(texts)

    for chunk, embedding in zip(chunks, embeddings):
        chunk.embedding = json.dumps(embedding.tolist())
        chunk.embedded_at = datetime.utcnow()

    db.commit()
    return len(chunks)
