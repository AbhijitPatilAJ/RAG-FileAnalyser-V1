"""
sql_search.py — Structured incident metric queries.

Detects if a question is asking about incident metrics and
executes the appropriate SQL query against the incidents table.
"""

import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.schemas import SQLContext


# ─── Intent detection patterns ────────────────────────────────────────────────
_METRIC_PATTERNS = [
    r"\bsla\b", r"\bslo\b", r"\bmeet\b", r"\bmet\b", r"\bbreac",
    r"\backnowledg", r"\btime.to", r"\bmttr\b", r"\bmtta\b",
    r"\baverage\b", r"\bavg\b", r"\bmedian\b", r"\bhow many\b",
    r"\bcount\b", r"\bincident", r"\blast week", r"\bpast \d+ day",
    r"\bresolv", r"\bdid we\b",
]

_SEVERITY_PATTERN = re.compile(r"SEV-([1-4])", re.IGNORECASE)


def _detect_severity(query: str) -> Optional[str]:
    """Extract severity from query, e.g. 'SEV-1' or 'SEV-2'."""
    match = _SEVERITY_PATTERN.search(query)
    if match:
        return f"SEV-{match.group(1)}"
    return None


def _is_metric_query(query: str) -> bool:
    """Return True if the query is likely asking for incident metrics."""
    q_lower = query.lower()
    return any(re.search(p, q_lower) for p in _METRIC_PATTERNS)


def run_sql_context(query: str, db: Session) -> SQLContext:
    """
    Detect if the query requires SQL data and run the appropriate query.

    Returns a SQLContext with the executed query, params, and result.
    If no SQL is needed, returns SQLContext(executed=False).
    """
    if not _is_metric_query(query):
        return SQLContext(executed=False)

    severity = _detect_severity(query)

    # Determine time range (default: last 7 days)
    days = 7
    if "30 day" in query.lower() or "last month" in query.lower():
        days = 30
    elif "14 day" in query.lower() or "two week" in query.lower():
        days = 14

    since_date = datetime.utcnow() - timedelta(days=days)

    # Build query based on what's being asked
    try:
        if severity:
            # Severity-specific metrics
            sql = text("""
                SELECT
                    severity,
                    COUNT(*) AS total_incidents,
                    ROUND(AVG(ack_time_mins), 2) AS avg_ack_time_mins,
                    ROUND(AVG(resolve_time_mins), 2) AS avg_resolve_time_mins,
                    SUM(CASE WHEN ack_time_mins IS NOT NULL THEN 1 ELSE 0 END) AS acknowledged_count,
                    GROUP_CONCAT(DISTINCT on_call_engineer ORDER BY on_call_engineer SEPARATOR ', ') AS engineers
                FROM incidents
                WHERE severity = :severity
                  AND created_at >= :since_date
                GROUP BY severity
            """)
            params = {"severity": severity, "since_date": since_date}
        else:
            # All severities summary
            sql = text("""
                SELECT
                    severity,
                    COUNT(*) AS total_incidents,
                    ROUND(AVG(ack_time_mins), 2) AS avg_ack_time_mins,
                    ROUND(AVG(resolve_time_mins), 2) AS avg_resolve_time_mins
                FROM incidents
                WHERE created_at >= :since_date
                GROUP BY severity
                ORDER BY severity
            """)
            params = {"since_date": since_date}

        result = db.execute(sql, params)
        rows = [dict(row._mapping) for row in result]

        # Add SLA compliance calculation for SEV-1/2 if asked
        sla_info = {}
        if severity in ("SEV-1", "SEV-2") and rows:
            sla_targets = {"SEV-1": 15.0, "SEV-2": 30.0}
            target = sla_targets.get(severity)
            if target:
                sla_sql = text("""
                    SELECT
                        COUNT(*) AS total,
                        SUM(CASE WHEN ack_time_mins <= :target THEN 1 ELSE 0 END) AS within_sla
                    FROM incidents
                    WHERE severity = :severity
                      AND created_at >= :since_date
                      AND ack_time_mins IS NOT NULL
                """)
                sla_result = db.execute(sla_sql, {
                    "target": target, "severity": severity, "since_date": since_date
                }).fetchone()
                if sla_result and sla_result.total > 0:
                    compliance_pct = round(sla_result.within_sla / sla_result.total * 100, 1)
                    sla_info = {
                        "sla_target_ack_mins": target,
                        "sla_compliance_pct": compliance_pct,
                        "within_sla": int(sla_result.within_sla),
                        "total_measured": int(sla_result.total),
                        "sla_met": compliance_pct >= 99.5,
                    }
                    if rows:
                        rows[0].update(sla_info)

        # Format SQL for display (replace :params with actual values for readability)
        display_sql = str(sql.text).strip()

        return SQLContext(
            executed=True,
            query=display_sql,
            params={k: str(v) for k, v in params.items()},
            result=rows if rows else "No incidents found for the specified period",
        )

    except Exception as e:
        return SQLContext(
            executed=True,
            query="Error executing query",
            params={},
            error=str(e),
        )
