from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Organization
from app.schemas import OrganizationOut

router = APIRouter(prefix="/api/organizations", tags=["organizations"])


@router.get("", response_model=List[OrganizationOut])
def list_active_organizations(db: Session = Depends(get_db)):
    """Public, read-only: which domains/organizations this platform supports, so the
    citizen-facing complaint page can render "What can I report?" from real system
    data rather than a hardcoded list. Every organization here serves the entire
    Gaza Strip - the response contains no location/coverage-area data because there
    is none to show."""
    return db.query(Organization).filter(Organization.active.is_(True)).order_by(Organization.name).all()
