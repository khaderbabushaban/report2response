"""
Tests the multi-agent routing architecture:
Orchestrator -> domain_router -> specialized agent (Food/Water/Medical/Shelter/Infrastructure)
"""
from app.agent import analyze_complaint
from app.agent.domain_router import determine_domain
from app.models import Category


def test_food_complaint_routes_to_food_agent(db_session):
    analysis = analyze_complaint(
        db_session,
        description="The food distribution point has run out of rations and people are going hungry.",
        location_context="Gaza, Gaza City",
        affected_people=None,
    )
    assert analysis.domain == "food"
    assert analysis.agent_used == "FoodAgent"
    assert analysis.category == Category.food


def test_water_complaint_routes_to_water_agent(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="There has been no water in Area A since this morning and around 50 households are affected.",
        location_context="Gaza, Gaza City",
        affected_people=None,
    )
    assert analysis.domain == "water"
    assert analysis.agent_used == "WaterAgent"
    assert analysis.category == Category.water


def test_medical_complaint_routes_to_medical_agent(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="Several people in Area C need urgent medical assistance right now.",
        location_context="Khan Younis, Khan Younis City",
        affected_people=None,
    )
    assert analysis.domain == "medical"
    assert analysis.agent_used == "MedicalAgent"
    assert analysis.category == Category.health
    assert analysis.severity is not None and analysis.severity.value != "low"


def test_shelter_complaint_routes_to_shelter_agent(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="The shelter in Area D is overcrowded and several families have nowhere safe to stay.",
        location_context="Rafah, Rafah City",
        affected_people=None,
    )
    assert analysis.domain == "shelter"
    assert analysis.agent_used == "ShelterAgent"
    assert analysis.category == Category.shelter


def test_infrastructure_complaint_routes_to_infrastructure_agent(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="There is debris blocking the main road in Area A after the storm.",
        location_context="Gaza, Gaza City",
        affected_people=None,
    )
    assert analysis.domain == "infrastructure"
    assert analysis.agent_used == "InfrastructureAgent"
    assert analysis.category == Category.roads


def test_ambiguous_complaint_has_no_domain_and_needs_review(db_session):
    analysis = analyze_complaint(
        db_session,
        description="Something strange is happening in the neighborhood, not sure what kind of issue.",
        location_context="Gaza, Gaza City",
        affected_people=None,
    )
    assert analysis.domain is None
    assert analysis.agent_used is None
    assert analysis.needs_human_review is True
    assert analysis.category == Category.other


def test_unsupported_domain_never_invokes_an_agent(db_session):
    analysis = analyze_complaint(
        db_session,
        description="I have a general question that doesn't relate to any specific problem.",
        location_context=None,
        affected_people=None,
    )
    assert analysis.domain is None
    assert analysis.agent_used is None
    assert analysis.needs_human_review is True


def test_domain_router_never_returns_unregistered_domain(db_session):
    from app.agent.domains import SUPPORTED_DOMAINS

    decision = determine_domain("There has been no water in Area A since this morning.")
    if decision.domain is not None:
        assert decision.domain in SUPPORTED_DOMAINS


def test_energy_complaint_routes_to_energy_agent(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="There has been a power outage and blackout in our area for two days.",
        location_context="Gaza, Gaza City",
        affected_people=None,
    )
    assert analysis.domain == "energy"
    assert analysis.agent_used == "EnergyAgent"
    assert analysis.category == Category.electricity


def test_education_complaint_routes_to_education_agent(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="The local school building was damaged and students have no classroom to learn in.",
        location_context="North Gaza, Jabalia",
        affected_people=None,
    )
    assert analysis.domain == "education"
    assert analysis.agent_used == "EducationAgent"
    assert analysis.category == Category.education


def test_agent_stays_within_its_own_categories(db_session):
    """A domain agent must never report a category it doesn't own - e.g. WaterAgent
    can only return water/sanitation, never health or roads."""
    from app.agent.domains.water_agent import WaterAgent

    agent = WaterAgent()
    result = agent.classify("There has been no water since this morning.", "Gaza, Gaza City", None)
    assert result["category"] in [c.value for c in agent.categories]
