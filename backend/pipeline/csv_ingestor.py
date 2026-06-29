"""
csv_ingestor.py — Imports incident CSV data into the incidents MySQL table.

Validates columns, coerces types, and upserts rows.
"""

import io
import csv
from datetime import datetime
from typing import Dict, Any, List

import pandas as pd
from sqlalchemy.orm import Session

from backend.models import Incident, IngestLog

# Expected columns and their types
REQUIRED_COLUMNS = {
    "severity",
    "title",
}
ALL_COLUMNS = {
    "id", "created_at", "severity", "title",
    "ack_time_mins", "resolve_time_mins", "on_call_engineer", "status"
}
VALID_SEVERITIES = {"SEV-1", "SEV-2", "SEV-3", "SEV-4"}
VALID_STATUSES = {"OPEN", "RESOLVED", "CLOSED"}


def ingest_csv(file_bytes: bytes, filename: str, db: Session) -> Dict[str, Any]:
    """
    Import a CSV of incidents into the incidents table.

    Returns a summary dict with rows_imported and any errors.
    """
    log = IngestLog(
        filename=filename,
        file_type="csv",
        status="processing",
        started_at=datetime.utcnow(),
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    errors: List[str] = []
    rows_imported = 0
    rows_skipped = 0

    try:
        # Read CSV with pandas
        df = pd.read_csv(io.BytesIO(file_bytes), encoding="utf-8")

        # Check required columns
        missing = REQUIRED_COLUMNS - set(df.columns.str.lower())
        if missing:
            raise ValueError(f"CSV missing required columns: {missing}")

        # Normalise column names to lowercase
        df.columns = df.columns.str.lower().str.strip()

        for idx, row in df.iterrows():
            row_num = idx + 2  # +2: 1-indexed + header row
            try:
                # Validate severity
                severity = str(row.get("severity", "")).strip().upper()
                if severity not in VALID_SEVERITIES:
                    errors.append(f"Row {row_num}: invalid severity '{severity}', skipped")
                    rows_skipped += 1
                    continue

                # Validate title
                title = str(row.get("title", "")).strip()
                if not title:
                    errors.append(f"Row {row_num}: empty title, skipped")
                    rows_skipped += 1
                    continue

                # Parse optional fields
                created_at = None
                if "created_at" in df.columns and pd.notna(row.get("created_at")):
                    try:
                        created_at = pd.to_datetime(row["created_at"]).to_pydatetime()
                    except Exception:
                        created_at = datetime.utcnow()

                ack_time = None
                if "ack_time_mins" in df.columns and pd.notna(row.get("ack_time_mins")):
                    try:
                        ack_time = float(row["ack_time_mins"])
                    except (ValueError, TypeError):
                        pass

                resolve_time = None
                if "resolve_time_mins" in df.columns and pd.notna(row.get("resolve_time_mins")):
                    try:
                        resolve_time = float(row["resolve_time_mins"])
                    except (ValueError, TypeError):
                        pass

                engineer = str(row.get("on_call_engineer", "")).strip() or None

                status_raw = str(row.get("status", "OPEN")).strip().upper()
                status = status_raw if status_raw in VALID_STATUSES else "OPEN"

                # Create incident record
                incident = Incident(
                    created_at=created_at or datetime.utcnow(),
                    severity=severity,
                    title=title,
                    ack_time_mins=ack_time,
                    resolve_time_mins=resolve_time,
                    on_call_engineer=engineer,
                    status=status,
                    imported_from=filename,
                )
                db.add(incident)
                rows_imported += 1

            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")
                rows_skipped += 1

        db.commit()

        log.status = "success"
        log.rows_imported = rows_imported
        log.error_message = "; ".join(errors) if errors else None
        log.completed_at = datetime.utcnow()
        db.commit()

        return {
            "filename": filename,
            "rows_imported": rows_imported,
            "rows_skipped": rows_skipped,
            "errors": errors,
            "status": "done",
        }

    except Exception as e:
        log.status = "error"
        log.error_message = str(e)
        log.completed_at = datetime.utcnow()
        db.commit()
        raise RuntimeError(f"CSV ingestion failed: {e}") from e
