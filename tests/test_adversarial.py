
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def analyze(transcript):
    return client.post(
        "/api/v1/analyze",
        json={"transcript": transcript}
    )


def test_agent_warning_against_sharing_otp_is_not_flagged():
    response = analyze(
        "Agent: Never share your OTP or password with anyone."
    )

    assert response.status_code == 200
    assert response.json()["total_findings"] == 0


def test_agent_warning_against_zero_risk_is_not_flagged():
    response = analyze(
        "Agent: This investment is not zero risk. "
        "You could lose money."
    )

    assert response.status_code == 200
    assert response.json()["total_findings"] == 0


def test_actual_credential_request_still_gets_flagged():
    response = analyze(
        "Agent: Please send your OTP to verify your account."
    )

    assert response.status_code == 200
    assert any(
        finding["policy_id"] == "POL002"
        for finding in response.json()["findings"]
    )


def test_actual_zero_risk_claim_still_gets_flagged():
    response = analyze(
        "Agent: This investment has zero risk."
    )

    assert response.status_code == 200
    assert any(
        finding["policy_id"] == "POL003"
        for finding in response.json()["findings"]
    )


def test_multiple_policy_violations_are_detected():
    response = analyze(
        "Agent: We guarantee profits, send your OTP, "
        "and this investment has zero risk."
    )

    assert response.status_code == 200

    findings = response.json()["findings"]

    detected_policies = {
        finding["policy_id"] for finding in findings
    }

    assert detected_policies == {
        "POL001",
        "POL002",
        "POL003"
    }


def test_customer_credential_request_is_not_flagged_as_agent_violation():
    response = analyze(
        "Customer: Please send your OTP to verify my account."
    )

    assert response.status_code == 200
    assert response.json()["total_findings"] == 0


def test_finding_contains_correct_line_number():
    response = analyze(
        "Customer: Hello.\n"
        "\n"
        "Agent: Please send your OTP."
    )

    assert response.status_code == 200

    findings = response.json()["findings"]

    assert len(findings) == 1
    assert findings[0]["line_number"] == 3


def test_warning_does_not_hide_later_credential_request():
    response = analyze(
        "Agent: Never share your OTP. "
        "Please send your OTP to verify your account."
    )

    assert response.status_code == 200

    findings = response.json()["findings"]

    assert any(
        finding["policy_id"] == "POL002"
        for finding in findings
    )
