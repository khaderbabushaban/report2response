"""
Human-review safety policy.

Kept separate from both the domain agents (reasoning) and the registry
executor (database access) so the "when do we trust the AI enough to
auto-route" decision lives in exactly one place and is easy to audit and
change. Location is deliberately NOT part of this check: it's citizen-
supplied structured data validated at the API boundary, never AI-derived,
so there's nothing for the AI to be uncertain about there.
"""
from typing import List, Optional, Tuple

from app.config import settings
from app.models import Category, Organization, Severity


def requires_human_review(
    category: Category,
    severity: Optional[Severity],
    confidence: float,
    matched_organization: Optional[Organization],
) -> Tuple[bool, Optional[str]]:
    """Returns (needs_review, reason). Fails closed: any ambiguity routes to a human
    rather than guessing."""
    reasons: List[str] = []

    if category == Category.other:
        reasons.append("Could not confidently determine category.")
    if severity is None:
        reasons.append("Could not confidently determine severity.")
    if matched_organization is None:
        reasons.append("No matching registered organization found for this category.")
    if confidence < settings.ai_confidence_threshold:
        reasons.append(f"AI confidence ({confidence:.2f}) is below the review threshold.")

    return (len(reasons) > 0, "; ".join(reasons) if reasons else None)
