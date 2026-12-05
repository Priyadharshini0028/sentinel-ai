
from app.services import audit_store


def test_audit_record_is_saved_and_retrieved(tmp_path, monkeypatch):
    monkeypatch.setattr(
        audit_store,
        "DB_PATH",
        tmp_path / "test_audit.db"
    )

    findings = [
        {
            "policy_id": "POL002",
            "policy_name": "Credential Request",
            "severity": "CRITICAL",
            "evidence": "Please share your OTP.",
            "line_number": 1,
            "recommendation": "Never request confidential credentials."
        }
    ]

    audit_store.save_audit(
        "conversation-001",
        "FLAGGED",
        findings
    )

    history = audit_store.get_audit_history()

    assert len(history) == 1
    assert history[0]["conversation_id"] == "conversation-001"
    assert history[0]["status"] == "FLAGGED"
    assert history[0]["total_findings"] == 1
    assert history[0]["findings"] == findings


def test_audit_history_returns_newest_first(tmp_path, monkeypatch):
    monkeypatch.setattr(
        audit_store,
        "DB_PATH",
        tmp_path / "test_audit.db"
    )

    audit_store.save_audit("conversation-001", "SAFE", [])
    audit_store.save_audit("conversation-002", "FLAGGED", [])

    history = audit_store.get_audit_history()

    assert len(history) == 2
    assert history[0]["conversation_id"] == "conversation-002"
    assert history[1]["conversation_id"] == "conversation-001"


def test_audit_history_respects_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        audit_store,
        "DB_PATH",
        tmp_path / "test_audit.db"
    )

    for number in range(5):
        audit_store.save_audit(
            f"conversation-{number}",
            "SAFE",
            []
        )

    history = audit_store.get_audit_history(limit=2)

    assert len(history) == 2
    assert history[0]["conversation_id"] == "conversation-4"
