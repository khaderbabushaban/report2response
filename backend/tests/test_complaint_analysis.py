from app.agent import analyze_complaint
from app.agent.registry_executor import find_matching_organization
from app.models import Category


def test_water_report_classified_and_routed(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="There has been no water in Gaza since this morning and around 50 households are affected.",
        location_context="Gaza, Gaza City",
        affected_people=None,
    )
    assert analysis.category == Category.water
    assert analysis.affected_people == 50  # extracted from text, not invented
    assert analysis.suggested_organization_id == seeded_orgs["water"].id
    assert analysis.needs_human_review is False


def test_no_affected_people_stays_null(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="No water since this morning.",
        location_context="Gaza, Gaza City",
        affected_people=None,
    )
    assert analysis.affected_people is None  # must NOT invent a number


def test_ambiguous_report_with_no_matching_org_needs_review(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="Something strange is happening in the neighborhood, not sure what kind of issue.",
        location_context="Gaza, Gaza City",
        affected_people=None,
    )
    assert analysis.category == Category.other
    assert analysis.needs_human_review is True
    assert analysis.suggested_organization_id is None


def test_find_matching_organization_never_invents_org(db_session):
    # No organizations exist in the registry at all
    org = find_matching_organization(db_session, Category.water)
    assert org is None


def test_health_emergency_gets_high_severity_regardless_of_small_population(db_session, seeded_orgs):
    analysis = analyze_complaint(
        db_session,
        description="Several people in Khan Younis need urgent medical assistance right now.",
        location_context="Khan Younis, Khan Younis City",
        affected_people=None,
    )
    assert analysis.category == Category.health
    assert analysis.severity.value in ("high", "critical")
