"""
Duplicate detection.

Deliberately simple and dependency-free: flags a new report as a *possible*
duplicate of a recent, still-open incident in the same category whose
description is textually similar and whose location overlaps. This is a
hint for the admin/org, never an automatic merge or rejection - a human
always makes the final call.
"""
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from typing import Optional, Tuple

from sqlalchemy.orm import Session

from app.models import Category, Incident, IncidentStatus

DUPLICATE_WINDOW_HOURS = 48
SIMILARITY_THRESHOLD = 0.6


def find_possible_duplicate(
    db: Session, description: str, governorate: str, city_or_area: str, category: Optional[Category]
) -> Tuple[Optional[int], Optional[float]]:
    if not category:
        return None, None

    cutoff = datetime.utcnow() - timedelta(hours=DUPLICATE_WINDOW_HOURS)
    candidates = (
        db.query(Incident)
        .filter(
            Incident.category == category,
            Incident.status != IncidentStatus.resolved,
            Incident.submitted_at >= cutoff,
        )
        .all()
    )

    best_id, best_score = None, 0.0
    for candidate in candidates:
        score = SequenceMatcher(None, description.lower(), candidate.raw_description.lower()).ratio()
        # Same structured location is a strong additional signal
        if candidate.governorate == governorate and candidate.city_or_area == city_or_area:
            score += 0.1
        score = min(score, 1.0)
        if score > best_score:
            best_id, best_score = candidate.id, score

    if best_id is not None and best_score >= SIMILARITY_THRESHOLD:
        return best_id, round(best_score, 2)
    return None, None
