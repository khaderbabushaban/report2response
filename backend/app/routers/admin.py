from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import require_admin
from app.database import get_db
from app.models import Incident, Organization, User
from app.routers.reports import assign_organization
from app.schemas import (
    AdminReviewUpdate, IncidentOut, OrganizationCreate, OrganizationOut, OrganizationUpdate,
)

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/incidents", response_model=List[IncidentOut])
def list_all_incidents(db: Session = Depends(get_db)):
    return db.query(Incident).order_by(Incident.submitted_at.desc()).all()


@router.get("/review", response_model=List[IncidentOut])
def list_review_queue(db: Session = Depends(get_db)):
    return (
        db.query(Incident)
        .filter(Incident.needs_human_review.is_(True))
        .order_by(Incident.submitted_at.asc())
        .all()
    )


@router.patch("/incidents/{incident_id}/review", response_model=IncidentOut)
def approve_and_assign(incident_id: int, payload: AdminReviewUpdate, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    org = db.query(Organization).filter(Organization.id == payload.organization_id).first()
    if not org:
        raise HTTPException(status_code=400, detail="Selected organization does not exist")
    if not org.active:
        raise HTTPException(status_code=400, detail="Selected organization is not active")

    if payload.category is not None:
        incident.category = payload.category
    if payload.severity is not None:
        incident.severity = payload.severity
    if payload.extracted_affected_people is not None:
        incident.extracted_affected_people = payload.extracted_affected_people
    incident.admin_notes = payload.admin_notes

    incident.organization_id = org.id
    incident.needs_human_review = False
    incident.review_reason = None
    incident.reviewed_by_admin = True

    assign_organization(db, incident)

    db.commit()
    db.refresh(incident)
    return incident


# ---------- Organization registry management ----------

@router.get("/organizations", response_model=List[OrganizationOut])
def list_organizations(db: Session = Depends(get_db)):
    return db.query(Organization).all()


@router.post("/organizations", response_model=OrganizationOut, status_code=201)
def create_organization(payload: OrganizationCreate, db: Session = Depends(get_db)):
    org = Organization(**payload.model_dump())
    db.add(org)
    db.commit()
    db.refresh(org)
    return org


@router.patch("/organizations/{org_id}", response_model=OrganizationOut)
def update_organization(org_id: str, payload: OrganizationUpdate, db: Session = Depends(get_db)):
    org = db.query(Organization).filter(Organization.id == org_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(org, field, value)
    db.commit()
    db.refresh(org)
    return org
