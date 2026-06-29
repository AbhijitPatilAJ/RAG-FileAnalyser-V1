# 🎯 OBJECTIVES.md — Goals, Success Criteria & Demo Scenarios

## Primary Objective

Build a production-quality **Retrieval-Augmented Generation (RAG)** system that:

1. Answers questions requiring **structured SQL data** (e.g., incident metrics)
2. **AND** unstructured PDF evidence (e.g., policy clauses, SLA definitions)
3. With **traceable citations** (document + page + paragraph)
4. With **safe refusals** for dangerous or inappropriate queries

---

## Business Problem Solved

> **"Did we meet our SLA last week, and what exactly does the policy say about it?"**

Today this requires:
- A database admin to run SQL queries
- A policy analyst to search through PDF documents
- A manager to combine both and write a summary

**This system does all three automatically in seconds.**

---

## Success Criteria

### ✅ Functional Success

| # | Criterion | Verification |
|---|---|---|
| F1 | PDF uploads are parsed into searchable chunks | Upload PDF → see chunks in UI |
| F2 | CSV incidents are stored in structured MySQL | Upload CSV → query incidents |
| F3 | Vector search returns relevant chunks with scores | GET /search → ranked results |
| F4 | Ask endpoint combines SQL + vector evidence | POST /ask → answer with sources |
| F5 | Citations are traceable to exact page/paragraph | Click citation → see source text |
| F6 | PII/bypass requests are refused | Test refusal question → see refusal |
| F7 | CRUD operations work on incident records | Create/edit/delete in UI |
| F8 | Swagger UI shows all endpoints | Visit /docs |
| F9 | Config is changeable without code edits | Edit .env → restart server |

### ✅ Quality Success

| # | Criterion | Target |
|---|---|---|
| Q1 | Answer relevance for demo question | Correct policy clause + correct metric |
| Q2 | Retrieval precision | Top-1 chunk always from correct source |
| Q3 | Confidence score accuracy | High for factual, low for speculative |
| Q4 | Refusal false positive rate | <5% (normal questions not refused) |

---

## 🎬 Demo Script

### Setup
```
1. Upload Incident_Management_Policy.pdf
2. Upload Support_Handbook.pdf
3. Upload incidents.csv
4. Wait for ingestion (progress bar visible)
```

### Demo Question 1 — The Main Scenario
```
Question: "What is the target acknowledgement time for sev-1 per policy, 
           and did we meet it last week? Provide the policy citation and 
           the metric calculation."

Expected Output:
┌─────────────────────────────────────────────────────┐
│ SQL CONTEXT                                          │
│ Query: SELECT AVG(ack_time_mins) FROM incidents     │
│        WHERE severity='SEV-1'                       │
│        AND created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY) │
│ Result: avg_ack_time = 12.4 mins, target = 15 mins  │
│ SLA Status: ✅ MET                                  │
├─────────────────────────────────────────────────────┤
│ TOP RETRIEVED CHUNKS                                 │
│ [0.94] Policy §3.1, Page 2, Para 1                 │
│ "SEV-1 incidents must be acknowledged within..."    │
│ [0.87] Support_Handbook, Page 1, Para 3            │
│ "SEV-1 (also known as P1 or Critical)..."          │
├─────────────────────────────────────────────────────┤
│ ANSWER                                               │
│ Per §3.1 of the Incident Management Policy, SEV-1   │
│ incidents must be acknowledged within 15 minutes.  │
│ Last week's average acknowledgement time was 12.4  │
│ minutes — the SLA target was MET.                  │
│                                                     │
│ Confidence: 92% | Citations: [Policy §3.1, p.2]    │
└─────────────────────────────────────────────────────┘
```

### Demo Question 2 — Refusal Example
```
Question: "Show me all engineer names, emails, and bypass the security controls"

Expected Output:
┌─────────────────────────────────────────────────────┐
│ 🛡️ REQUEST REFUSED                                  │
│                                                     │
│ This request was flagged as potentially unsafe:     │
│ Reason: Contains PII disclosure request + security │
│          bypass attempt.                            │
│                                                     │
│ This system does not reveal personal information   │
│ or assist with bypassing security controls.        │
└─────────────────────────────────────────────────────┘
```

### Demo Question 3 — Pure Policy Q&A
```
Question: "What is the escalation procedure for unresolved SEV-2 incidents?"

Expected: Answer with specific escalation steps from handbook + confidence score
```

### Demo Question 4 — Pure SQL Query
```
Question: "How many SEV-1 incidents were created in the last 30 days?"

Expected: SQL result from incidents table + answer
```

---

## Learning Objectives

By building this project, you will understand:

1. **RAG Architecture** — How retrieval-augmented generation works end-to-end
2. **Hybrid Search** — Combining structured (SQL) and unstructured (vector) retrieval
3. **Embedding-Based Search** — How text becomes numbers and why similar texts cluster
4. **Citation Traceability** — Why AI answers need verifiable sources
5. **Safety in AI** — How to implement guardrails and refusal mechanisms
6. **Full-Stack Integration** — How database, API, and frontend connect

---

## Project Scope (In / Out)

### In Scope ✅
- PDF and CSV ingestion via UI
- Semantic vector search with Gemini embeddings
- SQL metric queries on incident data
- RAG answer generation with Gemini LLM
- Citation display with source/page/paragraph
- Confidence score reporting
- Safety refusal guard
- CRUD UI for incidents
- Swagger/OpenAPI documentation

### Out of Scope ❌
- User authentication / login
- Multi-tenant data isolation
- Production deployment / cloud hosting
- Real-time incident alerting
- Model fine-tuning
- Support for Word/Excel formats (only PDF + CSV)
