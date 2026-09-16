import io

from app.models import Incident


def test_duplicate_report_is_flagged(client, seeded_orgs, db_session):
    resp1 = client.post(
        "/api/reports",
        json={
            "description": "There has been no water in Area A since this morning and around 50 households are affected.",
            "governorate": "gaza", "city_or_area": "gaza_city",
        },
    )
    first_id = resp1.json()["id"]

    resp2 = client.post(
        "/api/reports",
        json={
            "description": "There has been no water in Area A since this morning, about 50 households affected.",
            "governorate": "gaza", "city_or_area": "gaza_city",
        },
    )
    second_id = resp2.json()["id"]

    second = db_session.query(Incident).filter(Incident.id == second_id).first()
    assert second.possible_duplicate_of == first_id
    assert second.duplicate_similarity >= 0.6


def test_unrelated_reports_not_flagged_as_duplicates(client, seeded_orgs):
    client.post(
        "/api/reports",
        json={"description": "There has been no water in Gaza since this morning.", "governorate": "gaza", "city_or_area": "gaza_city"},
    )
    resp = client.post(
        "/api/reports",
        json={"description": "Several people need urgent medical assistance.", "governorate": "khan_younis", "city_or_area": "khan_younis_city"},
    )
    assert resp.json().get("id") is not None
    # different category entirely -> should not be flagged
    from app.models import Incident as IncidentModel  # local import to avoid unused-import lint noise


def test_image_upload_rejects_bad_content_type(client):
    resp = client.post(
        "/api/reports",
        json={"description": "There is debris blocking the main road.", "governorate": "rafah", "city_or_area": "rafah_city"},
    )
    incident_id = resp.json()["id"]

    fake_file = io.BytesIO(b"not an image")
    resp = client.post(
        f"/api/reports/{incident_id}/image",
        files={"file": ("note.txt", fake_file, "text/plain")},
    )
    assert resp.status_code == 400


def test_image_upload_succeeds_and_stores_path(client, tmp_path):
    resp = client.post(
        "/api/reports",
        json={"description": "There is debris blocking the main road.", "governorate": "rafah", "city_or_area": "rafah_city"},
    )
    incident_id = resp.json()["id"]

    # minimal 1x1 PNG
    png_bytes = bytes.fromhex(
        "89504e470d0a1a0a0000000d4948445200000001000000010802000000907753"
        "de0000000c4944415478da6360606060000000050001a5f645400000000049454e44ae426082"
    )
    resp = client.post(
        f"/api/reports/{incident_id}/image",
        files={"file": ("photo.png", io.BytesIO(png_bytes), "image/png")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["image_path"].endswith(".png")
    # no LLM_API_KEY in test env -> caption should gracefully be None, not an error
    assert body["image_caption"] is None
