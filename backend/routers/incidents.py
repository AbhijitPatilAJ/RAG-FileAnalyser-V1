"""
routers/incidents.py — Full CRUD for incident records.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import get_db
from backend.models import Incident
from backend.schemas import IncidentCreate, IncidentUpdate, IncidentResponse, IncidentListResponse

router = APIRouter()


@router.get("", response_model=IncidentListResponse, summary="List incidents with optional filtering")
def list_incidents(
    severity: Optional[str] = Query(None, description="Filter by severity (SEV-1, SEV-2, etc.)"),
    status: Optional[str] = Query(None, description="Filter by status (OPEN, RESOLVED, CLOSED)"),
    limit: int = Query(20, ge=1, le=100, description="Max results per page"),
    offset: int = Query(0, ge=0, description="Skip this many results"),
    db: Session = Depends(get_db),
):
    """
    List all incidents with optional filtering and pagination.

    Examples:
    - All open SEV-1 incidents: `?severity=SEV-1&status=OPEN`
    - Page 2 of results: `?limit=20&offset=20`
    """
    query = db.query(Incident)

    if severity:
        query = query.filter(Incident.severity == severity.upper())
    if status:
        query = query.filter(Incident.status == status.upper())

    total = query.count()
    items = query.order_by(Incident.created_at.desc()).offset(offset).limit(limit).all()

    return IncidentListResponse(total=total, limit=limit, offset=offset, items=items)


@router.post("", response_model=IncidentResponse, status_code=201, summary="Create a new incident")
def create_incident(
    data: IncidentCreate,
    db: Session = Depends(get_db),
):
    """
    Create a new incident record manually.

    Severity must be one of: SEV-1, SEV-2, SEV-3, SEV-4
    Status must be one of: OPEN, RESOLVED, CLOSED
    """
    incident = Incident(**data.model_dump())
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


@router.get("/{incident_id}", response_model=IncidentResponse, summary="Get a single incident")
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db),
):
    """Get details of a specific incident by ID."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")
    return incident


@router.put("/{incident_id}", response_model=IncidentResponse, summary="Update an incident")
def update_incident(
    incident_id: int,
    data: IncidentUpdate,
    db: Session = Depends(get_db),
):
    """
    Update an existing incident. Only provided fields will be updated.
    """
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")

    # Apply only the fields that were provided
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(incident, field, value)

    db.commit()
    db.refresh(incident)
    return incident


@router.delete("/{incident_id}", summary="Delete an incident")
def delete_incident(
    incident_id: int,
    db: Session = Depends(get_db),
):
    """
    Permanently delete an incident record.

    **Warning**: This action cannot be undone.
    """
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail=f"Incident {incident_id} not found")

    db.delete(incident)
    db.commit()
    return {"deleted": True, "id": incident_id}
