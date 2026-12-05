
from fastapi.testclient import TestClient

from app.main import app
from app.services import audit_store


client = TestClient(app)


def test_analysis_is_saved_and_available_through_api(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        audit_store,
        "DB_PATH",
        tmp_path / "api_audit.db"
    )

    response = client.post(
        "/api/v1/analyze",
        json={
            "transcript": "Agent: Please share your OTP with me."
        }
    )

    assert response.status_code == 200

    analysis = response.json()

    assert analysis["status"] == "FLAGGED"
    assert analysis["total_findings"] == 1

    history_response = client.get("/api/v1/audits")

    assert history_response.status_code == 200

    history = history_response.json()

    assert history["total_returned"] == 1
    assert history["audits"][0]["conversation_id"] == (
        analysis["conversation_id"]
    )
    assert history["audits"][0]["status"] == "FLAGGED"
