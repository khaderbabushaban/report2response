from app.models import Organization


def test_locations_endpoint_returns_governorates(client):
    resp = client.get("/api/locations")
    assert resp.status_code == 200
    governorates = resp.json()["governorates"]
    ids = [g["id"] for g in governorates]
    assert "north_gaza" in ids
    assert "gaza" in ids
    assert "deir_al_balah" in ids
    assert "khan_younis" in ids
    assert "rafah" in ids
    gaza = next(g for g in governorates if g["id"] == "gaza")
    assert any(c["id"] == "gaza_city" for c in gaza["cities"])


def test_report_rejects_invalid_governorate(client):
    resp = client.post(
        "/api/reports",
        json={"description": "There has been no water since this morning.", "governorate": "atlantis", "city_or_area": "gaza_city"},
    )
    assert resp.status_code == 422


def test_report_rejects_city_not_belonging_to_governorate(client):
    resp = client.post(
        "/api/reports",
        json={"description": "There has been no water since this morning.", "governorate": "rafah", "city_or_area": "jabalia"},
    )
    assert resp.status_code == 422


def test_report_stores_detailed_address(client, db_session):
    resp = client.post(
        "/api/reports",
        json={
            "description": "There has been no water since this morning.",
            "governorate": "gaza",
            "city_or_area": "gaza_city",
            "detailed_address": "Near Al-Shifa Hospital, beside the main market, building 12.",
        },
    )
    assert resp.status_code == 201
    from app.models import Incident

    incident = db_session.query(Incident).filter(Incident.id == resp.json()["id"]).first()
    assert incident.governorate == "gaza"
    assert incident.city_or_area == "gaza_city"
    assert incident.detailed_address == "Near Al-Shifa Hospital, beside the main market, building 12."


def test_organizations_are_gaza_wide_not_location_scoped(db_session, seeded_orgs):
    org = seeded_orgs["water"]
    assert not hasattr(org, "areas")
    from app.agent.registry_executor import find_matching_organization
    from app.models import Category

    matched = find_matching_organization(db_session, Category.water)
    assert matched.id == org.id


def test_public_organizations_endpoint_lists_active_orgs_only(client, db_session, seeded_orgs):
    resp = client.get("/api/organizations")
    assert resp.status_code == 200
    names = [o["name"] for o in resp.json()]
    assert seeded_orgs["water"].name in names
    assert seeded_orgs["education"].name in names
    assert all("areas" not in o for o in resp.json())


def test_new_domain_organizations_exist_alongside_existing_ones(db_session, seeded_orgs):
    categories_present = {o.category.value for o in db_session.query(Organization).all()}
    for expected in ["food", "water", "sanitation", "health", "shelter", "electricity", "roads", "telecommunications", "education"]:
        assert expected in categories_present
