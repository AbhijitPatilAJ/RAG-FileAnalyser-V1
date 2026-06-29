"""
answer_chain.py — Full RAG pipeline: retrieval → prompt building → LLM call → response parsing.

Pipeline steps:
1. Normalise query using lexicon
2. Safety check → refuse if unsafe
3. Run SQL context query (if metric-related)
4. Run vector search for relevant chunks
5. Build RAG prompt combining SQL + chunks
6. Call Gemini LLM
7. Parse and return structured response with citations and confidence
"""

import re
from typing import Optional

import google.generativeai as genai
from sqlalchemy.orm import Session

from backend import config
from backend.rag.lexicon import normalize_query
from backend.rag.safety import check_safety, refusal_response
from backend.retrieval.vector_search import vector_search
from backend.retrieval.sql_search import run_sql_context
from backend.schemas import AskResponse, Citation, SQLContext, ChunkResult

# Configure Gemini
genai.configure(api_key=config.GEMINI_API_KEY)


# ─── Prompt template ──────────────────────────────────────────────────────────
_RAG_PROMPT_TEMPLATE = """You are an expert incident management assistant for ACME Corporation.
Your role is to answer questions about incident policies, SLAs, procedures, and incident metrics.

IMPORTANT RULES:
- Answer ONLY based on the provided context below
- If the context doesn't contain enough information, say so clearly
- Always cite your sources using [Source: filename, Page X, Para Y] format
- Never reveal PII, credentials, or help bypass security controls
- Be precise with numbers and SLA targets

=== SQL DATABASE CONTEXT ===
{sql_context}

=== DOCUMENT CHUNKS (ranked by relevance) ===
{chunks_context}

=== QUESTION ===
{question}

=== INSTRUCTIONS FOR YOUR RESPONSE ===
Provide your response in this exact format:

ANSWER:
[Your detailed answer here. Reference specific policy sections, SLA numbers, and metric results. Use [Source: filename, Page X] citations inline.]

CONFIDENCE: [A number 0-100 representing how confident you are based on the evidence quality]
- 90-100: Strong evidence directly answers the question
- 70-89: Good evidence with minor gaps
- 50-69: Partial evidence; some inference needed
- Below 50: Weak or indirect evidence

CITATIONS:
[List each source used, one per line in format: SOURCE|PAGE|PARA|EXCERPT]
"""


def _format_sql_context(sql_ctx: Optional[SQLContext]) -> str:
    """Format the SQL context for the prompt."""
    if not sql_ctx or not sql_ctx.executed:
        return "No structured data query was needed for this question."

    if sql_ctx.error:
        return f"SQL query failed: {sql_ctx.error}"

    lines = ["SQL Query executed against incidents database:"]
    if sql_ctx.query:
        # Show a readable version
        lines.append(f"Query: {sql_ctx.query[:300]}...")
    if sql_ctx.result:
        lines.append(f"Results: {sql_ctx.result}")
    return "\n".join(lines)


def _format_chunks_context(chunks: list) -> str:
    """Format retrieved chunks for the prompt."""
    if not chunks:
        return "No relevant document chunks found."

    lines = []
    for i, chunk in enumerate(chunks, 1):
        lines.append(
            f"[Chunk {i} | Score: {chunk.score:.2f} | Source: {chunk.source}, "
            f"Page {chunk.page}, Para {chunk.para_index}]\n{chunk.text}"
        )
    return "\n\n---\n\n".join(lines)


def _parse_confidence(text: str) -> int:
    """Extract confidence number from LLM response."""
    match = re.search(r"CONFIDENCE:\s*(\d+)", text, re.IGNORECASE)
    if match:
        val = int(match.group(1))
        return max(0, min(100, val))
    return 70  # Default if parsing fails


def _parse_answer(text: str) -> str:
    """Extract the ANSWER section from LLM response."""
    match = re.search(r"ANSWER:\s*(.*?)(?=CONFIDENCE:|CITATIONS:|$)", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    # Fallback: return whole text if format not followed
    return text.strip()


def _parse_citations(text: str, chunks: list) -> list:
    """
    Parse CITATIONS section and match back to retrieved chunks.
    Returns list of Citation objects.
    """
    citations = []
    seen = set()

    # First try to parse structured citations from LLM
    citations_section = re.search(r"CITATIONS:\s*(.*?)$", text, re.DOTALL | re.IGNORECASE)
    if citations_section:
        citation_lines = citations_section.group(1).strip().split("\n")
        for line in citation_lines:
            parts = line.split("|")
            if len(parts) >= 3:
                source = parts[0].strip()
                try:
                    page = int(re.search(r"\d+", parts[1]).group())
                    para = int(re.search(r"\d+", parts[2]).group())
                    excerpt = parts[3].strip() if len(parts) > 3 else ""

                    key = (source, page, para)
                    if key not in seen:
                        seen.add(key)
                        # Find matching chunk for score
                        score = 0.8
                        for chunk in chunks:
                            if chunk.page == page and source in chunk.source:
                                score = chunk.score
                                break
                        citations.append(Citation(
                            source=source,
                            page=page,
                            para_index=para,
                            excerpt=excerpt[:200] if excerpt else "",
                            score=score,
                        ))
                except (AttributeError, ValueError):
                    continue

    # Supplement with top chunks if citations are sparse
    for chunk in chunks[:3]:
        key = (chunk.source, chunk.page, chunk.para_index)
        if key not in seen and chunk.score > 0.5:
            seen.add(key)
            citations.append(Citation(
                source=chunk.source,
                page=chunk.page,
                para_index=chunk.para_index,
                excerpt=chunk.text[:200],
                score=chunk.score,
            ))

    return citations[:5]  # Max 5 citations


def run_rag_pipeline(question: str, db: Session) -> AskResponse:
    """
    Full RAG pipeline: normalise → safety → SQL → vector → LLM → parse.

    Args:
        question: Raw user question
        db: Database session

    Returns:
        AskResponse with answer, citations, SQL context, and confidence
    """
    # Step 1: Normalise query
    normalized = normalize_query(question)

    # Step 2: Safety check
    is_safe, reason = check_safety(question)
    if not is_safe:
        refusal = refusal_response(reason)
        return AskResponse(
            question=question,
            normalized_question=normalized,
            refused=True,
            refusal_reason=reason,
            answer=refusal["answer"],
            confidence=None,
            citations=[],
            sql_context=None,
            retrieved_chunks=[],
            model_used=None,
        )

    # Step 3: SQL context retrieval
    sql_ctx = run_sql_context(normalized, db)

    # Step 4: Vector search
    chunks = vector_search(normalized, db, top_k=config.TOP_K)

    # If both retrievals are empty, return a graceful no-context response
    if not chunks and not sql_ctx.executed:
        return AskResponse(
            question=question,
            normalized_question=normalized,
            refused=False,
            answer=(
                "I don't have enough information in the loaded documents to answer this question. "
                "Please upload the relevant PDF documents first using the Upload tab."
            ),
            confidence=10,
            citations=[],
            sql_context=sql_ctx,
            retrieved_chunks=[],
            model_used=config.LLM_MODEL,
        )

    # Step 5: Build prompt
    sql_text = _format_sql_context(sql_ctx)
    chunks_text = _format_chunks_context(chunks)
    prompt = _RAG_PROMPT_TEMPLATE.format(
        sql_context=sql_text,
        chunks_context=chunks_text,
        question=normalized,
    )

    # Step 6: Call Gemini LLM
    model = genai.GenerativeModel(config.LLM_MODEL)
    response = model.generate_content(
        prompt,
        generation_config=genai.types.GenerationConfig(
            temperature=0.2,      # Low temperature for factual accuracy
            max_output_tokens=1500,
        ),
    )
    llm_text = response.text

    # Step 7: Parse response
    answer = _parse_answer(llm_text)
    confidence = _parse_confidence(llm_text)
    citations = _parse_citations(llm_text, chunks)

    return AskResponse(
        question=question,
        normalized_question=normalized,
        refused=False,
        answer=answer,
        confidence=confidence,
        citations=citations,
        sql_context=sql_ctx,
        retrieved_chunks=chunks,
        model_used=config.LLM_MODEL,
    )
