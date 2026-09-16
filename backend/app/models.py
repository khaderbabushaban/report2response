import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, Enum, Float, ForeignKey, Integer, String, Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class Category(str, enum.Enum):
    food = "food"
    water = "water"
    electricity = "electricity"
    health = "health"
    roads = "roads"
    shelter = "shelter"
    telecommunications = "telecommunications"
    sanitation = "sanitation"
    education = "education"
    other = "other"


class Severity(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class IncidentStatus(str, enum.Enum):
    new = "NEW"
    in_progress = "IN_PROGRESS"
    resolved = "RESOLVED"


class UserRole(str, enum.Enum):
    admin = "admin"
    organization = "organization"


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    category = Column(Enum(Category), nullable=False)
    responsibility = Column(String, nullable=False, default="")  # short description of what this org handles
    # Every organization serves the entire Gaza Strip - coverage is domain-based (via
    # `category`), not geographic. There is deliberately no area/region field here;
    # the incident carries the specific location, not the organization.
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    users = relationship("User", back_populates="organization")
    incidents = relationship("Incident", back_populates="organization")


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=gen_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    organization = relationship("Organization", back_populates="users")


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, autoincrement=True)  # human-friendly reference id (#1042)
    reference_code = Column(String, unique=True, index=True)

    # --- Citizen-submitted, raw ---
    raw_description = Column(Text, nullable=False)
    # Structured location, selected by the citizen (not AI-derived, never invented).
    governorate = Column(String, nullable=False)
    city_or_area = Column(String, nullable=False)
    detailed_address = Column(Text, nullable=True)
    reported_affected_people = Column(Integer, nullable=True)
    image_path = Column(String, nullable=True)
    reporter_contact = Column(String, nullable=True)  # optional citizen-provided contact info (not used for automated notifications)
    submitted_at = Column(DateTime, default=datetime.utcnow)

    # --- AI-derived ---
    category = Column(Enum(Category), nullable=True)
    severity = Column(Enum(Severity), nullable=True)
    extracted_affected_people = Column(Integer, nullable=True)
    summary = Column(Text, nullable=True)
    ai_confidence = Column(Float, nullable=True)
    ai_reasoning = Column(Text, nullable=True)
    domain = Column(String, nullable=True)       # e.g. "water" - the domain the Orchestrator routed to
    agent_used = Column(String, nullable=True)   # e.g. "WaterAgent" - which specialized agent produced the analysis
    needs_human_review = Column(Boolean, default=True)
    review_reason = Column(String, nullable=True)

    # --- Image / VLM (Phase 8) ---
    image_caption = Column(Text, nullable=True)  # VLM-generated description, if an image was attached

    # --- Duplicate detection (Phase 8) ---
    possible_duplicate_of = Column(Integer, ForeignKey("incidents.id"), nullable=True)
    duplicate_similarity = Column(Float, nullable=True)

    # --- Routing / lifecycle ---
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=True)
    status = Column(Enum(IncidentStatus), default=IncidentStatus.new)
    reviewed_by_admin = Column(Boolean, default=False)
    admin_notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    organization = relationship("Organization", back_populates="incidents")
