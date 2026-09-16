import logging
import random
import string
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.agent import analyze_complaint
from app.agent.domains import AGENT_REGISTRY
from app.agent.duplicate_detector import find_possible_duplicate
from app.agent.image_expert import SUPPORTED_TYPES, caption_image
from app.database import get_db
from app.locations import display_name
from app.models import Incident, IncidentStatus, Organization
from app.schemas import IncidentOut, ReportCreate, ReportSubmitted

router = APIRouter(prefix="/api/reports", tags=["reports"])
logger = logging.getLogger("report2response.reports")

UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
MAX_IMAGE_BYTES = 8 * 1024 * 1024  # 8MB


def _generate_reference_code() -> str:
    return "".join(random.choices(string.digits, k=4))


def assign_organization(db: Session, incident: Incident) -> None:
    """Shared by the automatic AI flow and the admin approval flow.
    Validates the organization exists and is active before assigning it -
    never trusts a suggested organization id blindly."""
    if not incident.organization_id:
        return
    org = db.query(Organization).filter(Organization.id == incident.organization_id).first()
    if not org or not org.active:
        incident.organization_id = None
        incident.needs_human_review = True
        incident.review_reason = "Suggested organization is invalid or inactive."
        return

    incident.status = IncidentStatus.new


@router.post("", response_model=ReportSubmitted, status_code=201)
def submit_report(payload: ReportCreate, db: Session = Depends(get_db)):
    incident = Incident(
        reference_code=_generate_reference_code(),
        raw_description=payload.description,
        governorate=payload.governorate,
        city_or_area=payload.city_or_area,
        detailed_address=payload.detailed_address,
        reported_affected_people=payload.affected_people,
        reporter_contact=payload.reporter_contact,
    )
    db.add(incident)
    db.flush()  # get incident.id without committing yet

    # ensure reference_code uniqueness (tiny collision risk with 4 digits)
    while db.query(Incident).filter(
        Incident.reference_code == incident.reference_code, Incident.id != incident.id
    ).first():
        incident.reference_code = _generate_reference_code()

    location_context = f"{display_name(payload.governorate)}, {display_name(payload.city_or_area)}"
    analysis = analyze_complaint(db, payload.description, location_context, payload.affected_people)

    incident.category = analysis.category
    incident.severity = analysis.severity
    incident.extracted_affected_people = analysis.affected_people
    incident.summary = analysis.summary
    incident.ai_confidence = analysis.confidence
    incident.ai_reasoning = analysis.reasoning
    incident.domain = analysis.domain
    incident.agent_used = analysis.agent_used
    incident.needs_human_review = analysis.needs_human_review
    incident.review_reason = analysis.review_reason

    dup_id, dup_score = find_possible_duplicate(
        db, payload.description, payload.governorate, payload.city_or_area, analysis.category
    )
    incident.possible_duplicate_of = dup_id
    incident.duplicate_similarity = dup_score

    if not analysis.needs_human_review and analysis.suggested_organization_id:
        incident.organization_id = analysis.suggested_organization_id
        assign_organization(db, incident)
    else:
        incident.status = IncidentStatus.new  # sits in the admin review queue until routed

    db.commit()
    db.refresh(incident)

    return ReportSubmitted(reference_code=incident.reference_code, id=incident.id)


@router.post("/{incident_id}/image", response_model=IncidentOut)
async def attach_image(incident_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Attach a photo to an already-submitted complaint. Runs image captioning if an
    LLM key is configured; always degrades gracefully otherwise."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    if file.content_type not in SUPPORTED_TYPES:
        raise HTTPException(status_code=400, detail=f"Unsupported image type: {file.content_type}")

    contents = await file.read()
    if len(contents) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=400, detail="Image exceeds 8MB limit")

    ext = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}[file.content_type]
    filename = f"{incident_id}-{uuid.uuid4().hex[:8]}{ext}"
    dest = UPLOAD_DIR / filename
    dest.write_bytes(contents)

    incident.image_path = f"/uploads/{filename}"
    # Route captioning through the specialized agent that already analyzed this
    # complaint's text, so the image is read with the same domain lens (e.g. the
    # MedicalAgent's image prompt avoids diagnosing, the FoodAgent's looks for
    # spoilage). Falls back to a generic caption if no agent was used (e.g. the
    # complaint went straight to human review without a domain match).
    agent = AGENT_REGISTRY.get(incident.domain) if incident.domain else None
    incident.image_caption = agent.describe_image(dest) if agent else caption_image(dest)

    db.commit()
    db.refresh(incident)
    return incident
