"""
Organization registry executor.

The only function in the system allowed to select an organization for routing.
It only ever returns rows that exist in the database - the domain agents and
the LLM never see or choose an organization ID directly.

Every organization serves the entire Gaza Strip; matching is purely by domain
(Category), never by the incident's location. The incident carries the exact
geographic location - the organization does not need one to be selected.
"""
from typing import Optional

from sqlalchemy.orm import Session

from app.models import Category, Organization


def find_matching_organization(db: Session, category: Category) -> Optional[Organization]:
    return (
        db.query(Organization)
        .filter(Organization.category == category, Organization.active.is_(True))
        .first()
    )
