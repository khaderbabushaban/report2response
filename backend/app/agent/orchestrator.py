"""
Complaint analysis orchestrator.

This is a genuine two-stage routing pipeline, not a single agent wearing a
different label:

  1. domain_router decides WHICH domain a complaint belongs to, constrained
     to the domains that actually have a registered specialized agent
     (AGENT_REGISTRY). The Orchestrator never invents a domain and never
     lets the LLM instantiate an agent directly - it only maps a returned
     domain *string* through the application-controlled registry.
  2. The matched specialized agent (FoodAgent / WaterAgent / MedicalAgent /
     ShelterAgent / EnergyAgent / InfrastructureAgent / EducationAgent)
     performs the deeper structured analysis - deciding the exact category
     within its domain, severity, affected people - using domain-specific
     instructions and (for some domains) domain-specific severity policy.
  3. The Orchestrator then asks the registry executor to find a real,
     matching organization (Gaza-wide, domain-only match - never
     location-based), and the safety policy whether a human needs to
     review the result, before assembling and validating the final output.

Location is intentionally NOT part of this pipeline: it's structured,
citizen-supplied data (governorate/city/address) validated at the API
boundary, carried on the Incident itself, and used only as context text
handed to the agent - never extracted, re-derived, or used to pick an
organization.

If the domain can't be confidently determined, no agent is invoked at all -
the complaint goes straight to human review.
"""
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.agent import registry_executor, safety
from app.agent.domain_router import determine_domain
from app.agent.domains import AGENT_REGISTRY
from app.models import Category, Severity
from app.schemas import AIAnalysis

# Below this, we don't trust the domain routing enough to hand the complaint to an agent.
MIN_DOMAIN_CONFIDENCE = 0.5


def _fallback_to_human_review(description: str, reason: str, domain: str | None = None) -> AIAnalysis:
    return AIAnalysis(
        category=Category.other,
        severity=None,
        affected_people=None,
        summary=description.strip()[:200],
        confidence=0.0,
        needs_human_review=True,
        review_reason=reason,
        suggested_organization_id=None,
        reasoning=None,
        domain=domain,
        agent_used=None,
    )


def analyze_complaint(
    db: Session, description: str, location_context: str | None, affected_people: int | None
) -> AIAnalysis:
    """`location_context` is a human-readable string (e.g. "Gaza, Gaza City") passed
    through to the agent purely as context - it is never extracted or validated here."""
    # ---- Stage 1: Orchestrator decides which domain this complaint belongs to ----
    domain_decision = determine_domain(description)

    if domain_decision.domain is None or domain_decision.confidence < MIN_DOMAIN_CONFIDENCE:
        return _fallback_to_human_review(
            description,
            "Could not confidently determine the complaint domain - no specialized agent was invoked.",
            domain=domain_decision.domain,
        )

    agent = AGENT_REGISTRY.get(domain_decision.domain)
    if agent is None:
        return _fallback_to_human_review(
            description, "No specialized agent is registered for the determined domain.", domain=domain_decision.domain
        )

    # ---- Stage 2: the specialized agent performs the domain-specific analysis ----
    extraction = agent.classify(description, location_context, affected_people)

    try:
        category = Category(extraction.get("category", "other"))
        if category not in agent.categories:
            category = Category.other  # agent must stay within its own owned categories
    except ValueError:
        category = Category.other

    try:
        severity = Severity(extraction["severity"]) if extraction.get("severity") else None
    except ValueError:
        severity = None

    agent_confidence = float(extraction.get("confidence", 0.0))
    combined_confidence = min(domain_decision.confidence, agent_confidence)

    # ---- Organization matching (Gaza-wide, domain-only - never location-based) ----
    matched_org = (
        registry_executor.find_matching_organization(db, category) if category != Category.other else None
    )

    needs_review, review_reason = safety.requires_human_review(category, severity, combined_confidence, matched_org)

    result = {
        "category": category.value,
        "severity": severity.value if severity else None,
        "affected_people": extraction.get("affected_people"),
        "summary": extraction.get("summary", description.strip()[:200]),
        "confidence": combined_confidence,
        "needs_human_review": needs_review,
        "review_reason": review_reason,
        "suggested_organization_id": matched_org.id if matched_org else None,
        "reasoning": extraction.get("reasoning"),
        "domain": domain_decision.domain,
        "agent_used": type(agent).__name__,
    }

    try:
        return AIAnalysis(**result)
    except ValidationError as e:
        return _fallback_to_human_review(description, f"AI output failed validation: {e}", domain=domain_decision.domain)
