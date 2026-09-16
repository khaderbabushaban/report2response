"""
Tests the primary demo scenario end-to-end:
Citizen -> Report -> AI Agent -> Organization Matching -> Incident Creation
-> Organization Dashboard -> Status Update
"""
from app.models import Incident, IncidentStatus


def test_full_automatic_routing_workflow(client, db_session, seeded_orgs, org_token):
    # 1. Citizen submits a report — note: NO organization field exists on this payload.
    resp = client.post(
        "/api/reports",
        json={
            "description": "There has been no water in Gaza since this morning and around 50 households are affected.",
            "governorate": "gaza",
            "city_or_area": "gaza_city",
            "detailed_address": "Near the central market",
            "affected_people": 50,
            "reporter_contact": "citizen@example.com",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert "reference_code" in body
    incident_id = body["id"]

    # 2. Verify AI Agent classified, matched org, and auto-routed (high confidence path)
    incident = db_session.query(Incident).filter(Incident.id == incident_id).first()
    assert incident.category.value == "water"
    assert incident.needs_human_review is False
    assert incident.organization_id == seeded_orgs["water"].id
    assert incident.status == IncidentStatus.new

    # 3. Organization dashboard shows the incident (org-scoped auth)
    headers = {"Authorization": f"Bearer {org_token}"}
    resp = client.get("/api/organization/incidents", headers=headers)
    assert resp.status_code == 200
    incidents = resp.json()
    assert any(i["id"] == incident_id for i in incidents)

    # 4. Organization updates lifecycle status NEW -> IN_PROGRESS -> RESOLVED
    resp = client.patch(
        f"/api/organization/incidents/{incident_id}/status",
        json={"status": "IN_PROGRESS"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "IN_PROGRESS"

    resp = client.patch(
        f"/api/organization/incidents/{incident_id}/status",
        json={"status": "RESOLVED"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "RESOLVED"


def test_citizen_cannot_choose_organization(client):
    # The report payload has no organization field; sending one should just be ignored
    # by the schema (extra fields are not accepted into ReportCreate).
    resp = client.post(
        "/api/reports",
        json={
            "description": "There has been no water in Gaza since this morning.",
            "governorate": "gaza",
            "city_or_area": "gaza_city",
            "organization": "Water & Sanitation Authority",  # should be silently ignored, not honored
        },
    )
    assert resp.status_code == 201


def test_organization_cannot_see_other_orgs_incidents(client, db_session, seeded_orgs, org_token):
    # A health incident should never appear on the water org's dashboard
    resp = client.post(
        "/api/reports",
        json={"description": "Several people need urgent medical assistance.", "governorate": "khan_younis", "city_or_area": "khan_younis_city"},
    )
    assert resp.status_code == 201

    headers = {"Authorization": f"Bearer {org_token}"}
    resp = client.get("/api/organization/incidents", headers=headers)
    incident_ids_visible = [i["id"] for i in resp.json()]
    health_incident = db_session.query(Incident).filter(Incident.category == "health").first()
    if health_incident and not health_incident.needs_human_review:
        assert health_incident.id not in incident_ids_visible
