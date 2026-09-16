from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from app.locations import is_valid_city_for_governorate, is_valid_governorate
from app.models import Category, IncidentStatus, Severity, UserRole


# ---------- Citizen complaint ----------

class ReportCreate(BaseModel):
    description: str = Field(..., min_length=10, max_length=4000)
    governorate: str = Field(..., min_length=1)
    city_or_area: str = Field(..., min_length=1)
    detailed_address: Optional[str] = Field(None, max_length=500)
    affected_people: Optional[int] = Field(None, ge=0)
    reporter_contact: Optional[str] = Field(None, max_length=200)

    @model_validator(mode="after")
    def validate_location(self):
        if not is_valid_governorate(self.governorate):
            raise ValueError(f"'{self.governorate}' is not a supported governorate.")
        if not is_valid_city_for_governorate(self.governorate, self.city_or_area):
            raise ValueError(f"'{self.city_or_area}' is not a valid city/area for the selected governorate.")
        return self


class ReportSubmitted(BaseModel):
    reference_code: str
    id: int
    message: str = "Complaint submitted successfully."


# ---------- AI Agent structured output (validated before any DB write) ----------

class AIAnalysis(BaseModel):
    category: Category
    severity: Optional[Severity] = None
    affected_people: Optional[int] = None
    summary: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    needs_human_review: bool
    review_reason: Optional[str] = None
    suggested_organization_id: Optional[str] = None
    reasoning: Optional[str] = None
    domain: Optional[str] = None       # which domain the Orchestrator routed to, e.g. "water"
    agent_used: Optional[str] = None   # which specialized agent produced this analysis, e.g. "WaterAgent"

    @field_validator("confidence")
    @classmethod
    def clamp_confidence(cls, v):
        return max(0.0, min(1.0, v))


# ---------- Organization ----------

class OrganizationCreate(BaseModel):
    name: str
    category: Category
    responsibility: str = ""
    active: bool = True


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[Category] = None
    responsibility: Optional[str] = None
    active: Optional[bool] = None


class OrganizationOut(BaseModel):
    id: str
    name: str
    category: Category
    responsibility: str
    active: bool

    model_config = ConfigDict(from_attributes=True)


# ---------- Incident ----------

class IncidentOut(BaseModel):
    id: int
    reference_code: str
    raw_description: str
    governorate: str
    city_or_area: str
    detailed_address: Optional[str]
    reported_affected_people: Optional[int]
    reporter_contact: Optional[str]
    submitted_at: datetime

    category: Optional[Category]
    severity: Optional[Severity]
    extracted_affected_people: Optional[int]
    summary: Optional[str]
    ai_confidence: Optional[float]
    needs_human_review: bool
    review_reason: Optional[str]

    organization_id: Optional[str]
    status: IncidentStatus
    reviewed_by_admin: bool

    domain: Optional[str] = None
    agent_used: Optional[str] = None

    image_path: Optional[str] = None
    image_caption: Optional[str] = None
    possible_duplicate_of: Optional[int] = None
    duplicate_similarity: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)


class IncidentStatusUpdate(BaseModel):
    status: IncidentStatus


class AdminReviewUpdate(BaseModel):
    category: Optional[Category] = None
    severity: Optional[Severity] = None
    extracted_affected_people: Optional[int] = None
    organization_id: str
    admin_notes: Optional[str] = None


# ---------- Auth ----------

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: UserRole
    organization_id: Optional[str] = None


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole
    organization_id: Optional[str] = None
