from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import require_organization
from app.database import get_db
from app.models import Incident, User
from app.schemas import IncidentOut, IncidentStatusUpdate

router = APIRouter(prefix="/api/organization", tags=["organization"])


@router.get("/incidents", response_model=List[IncidentOut])
def list_my_incidents(
    db: Session = Depends(get_db), user: User = Depends(require_organization)
):
    return (
        db.query(Incident)
        .filter(Incident.organization_id == user.organization_id)
        .order_by(Incident.submitted_at.desc())
        .all()
    )


@router.get("/incidents/{incident_id}", response_model=IncidentOut)
def get_my_incident(
    incident_id: int, db: Session = Depends(get_db), user: User = Depends(require_organization)
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id, Incident.organization_id == user.organization_id)
        .first()
    )
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.patch("/incidents/{incident_id}/status", response_model=IncidentOut)
def update_status(
    incident_id: int,
    payload: IncidentStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_organization),
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id, Incident.organization_id == user.organization_id)
        .first()
    )
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    incident.status = payload.status
    db.commit()
    db.refresh(incident)
    return incident
