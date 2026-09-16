"""
Tests the secondary demo scenario end-to-end:
Citizen -> Report -> AI Agent Uncertain -> Admin Review -> Admin Selects Organization
-> Approve & Assign -> Organization Dashboard
"""
from app.models import Incident, IncidentStatus


def test_ambiguous_report_routes_to_admin_then_gets_approved(
    client, db_session, seeded_orgs, admin_token, org_token
):
    # 1. Citizen submits an ambiguous report (AI should be uncertain: unclear category)
    resp = client.post(
        "/api/reports",
        json={"description": "Something is wrong near my house, not sure what exactly.", "governorate": "gaza", "city_or_area": "gaza_city"},
    )
    assert resp.status_code == 201
    incident_id = resp.json()["id"]

    incident = db_session.query(Incident).filter(Incident.id == incident_id).first()
    assert incident.needs_human_review is True
    assert incident.organization_id is None

    # 2. Incident appears in the Admin Review Queue
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    resp = client.get("/api/admin/review", headers=admin_headers)
    assert resp.status_code == 200
    review_ids = [i["id"] for i in resp.json()]
    assert incident_id in review_ids

    # 3. Admin selects/corrects category and organization, then approves
    resp = client.patch(
        f"/api/admin/incidents/{incident_id}/review",
        json={
            "category": "water",
            "severity": "medium",
            "organization_id": seeded_orgs["water"].id,
            "admin_notes": "Reviewed manually — likely a water issue based on caller follow-up.",
        },
        headers=admin_headers,
    )
    assert resp.status_code == 200
    updated = resp.json()
    assert updated["needs_human_review"] is False
    assert updated["organization_id"] == seeded_orgs["water"].id

    # 4. Incident now visible on the organization's dashboard
    org_headers = {"Authorization": f"Bearer {org_token}"}
    resp = client.get("/api/organization/incidents", headers=org_headers)
    assert any(i["id"] == incident_id for i in resp.json())


def test_admin_review_rejects_invalid_organization_id(client, admin_token):
    resp = client.post(
        "/api/reports",
        json={"description": "Unclear issue reported near the market.", "governorate": "gaza", "city_or_area": "gaza_city"},
    )
    incident_id = resp.json()["id"]

    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    resp = client.patch(
        f"/api/admin/incidents/{incident_id}/review",
        json={"organization_id": "does-not-exist"},
        headers=admin_headers,
    )
    assert resp.status_code == 400


def test_review_queue_requires_admin_role(client, org_token):
    headers = {"Authorization": f"Bearer {org_token}"}
    resp = client.get("/api/admin/review", headers=headers)
    assert resp.status_code == 403
