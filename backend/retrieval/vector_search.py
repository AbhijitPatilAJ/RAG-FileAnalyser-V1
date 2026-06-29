"""
vector_search.py — Semantic vector search using cosine similarity.

How it works:
1. Load all chunk embeddings from MySQL into a NumPy matrix
2. Embed the user query using Google Gemini
3. Compute cosine similarity between query vector and all chunk vectors
4. Return the top-K most similar chunks with their scores
"""

import json
from typing import List

import numpy as np
from sqlalchemy.orm import Session

from backend.models import DocChunk
from backend.pipeline.embedder import embed_query
from backend.schemas import ChunkResult
from backend import config


def _cosine_similarity(query_vec: np.ndarray, matrix: np.ndarray) -> np.ndarray:
    """
    Compute cosine similarity between a single query vector and a matrix of vectors.

    Returns an array of similarity scores (0.0 to 1.0).
    """
    # Normalise query vector
    query_norm = query_vec / (np.linalg.norm(query_vec) + 1e-10)
    # Normalise all chunk vectors (row-wise)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-10
    matrix_norm = matrix / norms
    # Dot product gives cosine similarity
    return matrix_norm @ query_norm


def vector_search(query: str, db: Session, top_k: int = None) -> List[ChunkResult]:
    """
    Search for the most relevant document chunks using semantic similarity.

    Args:
        query: The user's search query (already normalised)
        db: Database session
        top_k: Number of results to return (defaults to config.TOP_K)

    Returns:
        List of ChunkResult objects sorted by similarity score (highest first)
    """
    if top_k is None:
        top_k = config.TOP_K

    # Load all embedded chunks from database
    chunks = (
        db.query(DocChunk)
        .filter(DocChunk.embedding != None)
        .all()
    )

    if not chunks:
        return []

    # Parse embeddings into NumPy matrix
    chunk_list = []
    embedding_matrix = []

    for chunk in chunks:
        try:
            emb = json.loads(chunk.embedding)
            embedding_matrix.append(emb)
            chunk_list.append(chunk)
        except (json.JSONDecodeError, TypeError):
            continue  # Skip chunks with corrupt embeddings

    if not chunk_list:
        return []

    matrix = np.array(embedding_matrix, dtype=np.float32)

    # Embed the query
    query_vec = np.array(embed_query(query), dtype=np.float32)

    # Compute cosine similarities
    scores = _cosine_similarity(query_vec, matrix)

    # Get top-K indices
    top_indices = np.argsort(scores)[::-1][:top_k]

    # Build results
    results = []
    for idx in top_indices:
        score = float(scores[idx])
        if score < 0.0:
            score = 0.0
        chunk = chunk_list[idx]
        results.append(
            ChunkResult(
                chunk_id=chunk.id,
                source=chunk.source,
                page=chunk.page,
                para_index=chunk.para_index,
                text=chunk.text,
                score=round(score, 4),
            )
        )

    return results
