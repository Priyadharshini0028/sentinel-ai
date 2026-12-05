
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_credential_request_is_detected():
    response = client.post(
        "/api/v1/analyze",
        json={
            "transcript": "Agent: Please share your OTP with me."
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "FLAGGED"
    assert data["critical_findings"] >= 1
    assert any(
        finding["policy_id"] == "POL002"
        for finding in data["findings"]
    )


def test_misleading_financial_claim_is_detected():
    response = client.post(
        "/api/v1/analyze",
        json={
            "transcript": "Agent: This investment has zero risk."
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "FLAGGED"
    assert any(
        finding["policy_id"] == "POL003"
        for finding in data["findings"]
    )


def test_customer_credential_request_is_not_agent_violation():
    response = client.post(
        "/api/v1/analyze",
        json={
            "transcript": "Customer: Can you tell me how to reset my password?"
        }
    )

    assert response.status_code == 200
    assert response.json()["total_findings"] == 0


def test_customer_financial_claim_is_not_agent_violation():
    response = client.post(
        "/api/v1/analyze",
        json={
            "transcript": "Customer: I heard this investment has zero risk."
        }
    )

    assert response.status_code == 200
    assert response.json()["total_findings"] == 0
