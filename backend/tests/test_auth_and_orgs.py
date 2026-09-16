def test_login_wrong_password_rejected(client, admin_user):
    resp = client.post("/api/auth/login", json={"email": "admin@test.example.com", "password": "wrong"})
    assert resp.status_code == 401


def test_unauthenticated_request_rejected(client):
    resp = client.get("/api/admin/incidents")
    assert resp.status_code == 401


def test_admin_can_create_and_update_organization(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    resp = client.post(
        "/api/admin/organizations",
        json={
            "name": "Sanitation Response Team",
            "category": "sanitation",
            "responsibility": "Waste and sanitation issues.",
        },
        headers=headers,
    )
    assert resp.status_code == 201
    org_id = resp.json()["id"]

    resp = client.patch(
        f"/api/admin/organizations/{org_id}", json={"active": False}, headers=headers
    )
    assert resp.status_code == 200
    assert resp.json()["active"] is False


def test_organization_role_cannot_manage_organizations(client, org_token):
    headers = {"Authorization": f"Bearer {org_token}"}
    resp = client.get("/api/admin/organizations", headers=headers)
    assert resp.status_code == 403
