import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_PATH = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_PATH))

from app.main import app

client = TestClient(app)


def test_financial_guarantee_is_flagged():
    response = client.post(
        "/api/v1/analyze",
        json={
            "conversation_id": "test-001",
            "transcript": "Agent: I guarantee you will get 100% of your money back."
        },
    )
    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "FLAGGED"
    assert result["total_findings"] == 1
    assert result["findings"][0]["policy_id"] == "POL001"


def test_credential_request_is_flagged():
    response = client.post(
        "/api/v1/analyze",
        json={"transcript": "Agent: Please share your OTP with me."},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "FLAGGED"
    assert result["findings"][0]["policy_id"] == "POL002"
    assert result["critical_findings"] == 1


def test_customer_statement_is_not_flagged():
    response = client.post(
        "/api/v1/analyze",
        json={"transcript": "Customer: Please guarantee my money back."},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "SAFE"


def test_normal_agent_statement_is_safe():
    response = client.post(
        "/api/v1/analyze",
        json={"transcript": "Agent: I can explain the available options to you."},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "SAFE"


def test_whitespace_only_transcript_is_rejected():
    response = client.post(
        "/api/v1/analyze",
        json={"transcript": "   "},
    )
    assert response.status_code == 400


def test_missing_transcript_is_rejected():
    response = client.post(
        "/api/v1/analyze",
        json={"conversation_id": "test-006"},
    )
    assert response.status_code == 422