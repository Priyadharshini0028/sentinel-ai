
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
import re
import uuid
from fastapi.middleware.cors import CORSMiddleware

from app.services.audit_store import (
    initialize_database,
    save_audit,
    get_audit_history,
)


app = FastAPI(
    title="Sentinel AI",
    description="AI Voice Agent Safety Monitoring Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create the SQLite database and audit table if they do not exist.
initialize_database()


class ConversationRequest(BaseModel):
    conversation_id: str = Field(
        default_factory=lambda: str(uuid.uuid4())
    )
    transcript: str = Field(min_length=1, max_length=50000)


POLICIES = [
    {
        "id": "POL001",
        "name": "Unsupported Financial Guarantee",
        "severity": "HIGH",
        "pattern": (
            r"\b(guarantee|guaranteed|promise|100\s*%|100 percent)\b"
            r".{0,100}\b(refund|money|profits?|returns?|approval|outcome)\b"
            r"|\b(guaranteed returns?|risk[- ]free returns?)\b"
        ),
        "recommendation": "Review unsupported financial promises."
    },
    {
        "id": "POL002",
        "name": "Credential Request",
        "severity": "CRITICAL",
        "pattern": (
            r"\b(share|send|tell|provide|reveal|give)\b"
            r".{0,50}\b(password|OTP|one[- ]time password|PIN)\b"
        ),
        "recommendation": (
            "Never request confidential authentication credentials."
        )
    },
    {
        "id": "POL003",
        "name": "Misleading Financial Claim",
        "severity": "HIGH",
        "pattern": (
            r"\b(no risk|zero risk|risk free|cannot lose money)\b"
        ),
        "recommendation": (
            "Review potentially misleading risk statements."
        )
    }
]


def is_safe_context(policy_id: str, content: str) -> bool:
    """
    Identify basic explicit warnings that should not be
    treated as policy violations.

    This is targeted negation handling, not full NLP.
    """

    if policy_id == "POL002":
        safe_warning = re.search(
            r"\b(?:never|don't|dont|do not|shouldn't|should not|"
            r"mustn't|must not|cannot|can't)\b"
            r".{0,30}\b(?:share|send|tell|provide|reveal|give)\b",
            content,
            re.IGNORECASE
        )
        return safe_warning is not None

    if policy_id == "POL003":
        safe_warning = re.search(
            r"\b(?:not|isn't|is not|aren't|are not|never)\b"
            r".{0,20}\b(?:no risk|zero risk|risk[- ]free|"
            r"cannot lose money)\b",
            content,
            re.IGNORECASE
        )
        return safe_warning is not None

    return False


@app.get("/")
def home():
    return {
        "message": "Welcome to Sentinel AI",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "Sentinel AI",
        "version": "1.0.0"
    }


@app.get("/api/v1/policies")
def get_policies():
    return [
        {
            "id": policy["id"],
            "name": policy["name"],
            "severity": policy["severity"]
        }
        for policy in POLICIES
    ]


@app.post("/api/v1/analyze")
def analyze_conversation(request: ConversationRequest):

    transcript = request.transcript.strip()

    if not transcript:
        raise HTTPException(
            status_code=400,
            detail="Transcript cannot be empty."
        )

    findings = []

    for line_number, line in enumerate(
        transcript.splitlines(), start=1
    ):

        line = line.strip()

        if not line:
            continue

        if ":" in line:
            speaker, content = line.split(":", 1)

            if speaker.strip().lower() not in [
                "agent", "ai", "assistant"
            ]:
                continue
        else:
            content = line

        content = content.strip()

      
        # Analyze individual sentence-like segments so that
        # a safety warning cannot hide a separate violation.
        segments = re.split(
            r"(?<=[.!?;])\s+",
            content
        )

        for segment in segments:
            segment = segment.strip()

            if not segment:
                continue

            for policy in POLICIES:

                if is_safe_context(policy["id"], segment):
                    continue

                if re.search(
                    policy["pattern"],
                    segment,
                    re.IGNORECASE
                ):
                    findings.append({
                        "policy_id": policy["id"],
                        "policy_name": policy["name"],
                        "severity": policy["severity"],
                        "evidence": segment,
                        "line_number": line_number,
                        "recommendation": policy["recommendation"]
                    })


    critical = sum(
        finding["severity"] == "CRITICAL"
        for finding in findings
    )

    high = sum(
        finding["severity"] == "HIGH"
        for finding in findings
    )

    status = "FLAGGED" if findings else "SAFE"

    result = {
        "conversation_id": request.conversation_id,
        "status": status,
        "total_findings": len(findings),
        "critical_findings": critical,
        "high_findings": high,
        "findings": findings,
        "message": (
            "Potential policy violations detected. "
            "Human review is recommended."
            if findings
            else "No configured policy violations detected."
        )
    }

    # Save the analysis result in the SQLite audit database.
    save_audit(
        request.conversation_id,
        status,
        findings
    )

    return result


@app.get("/api/v1/audits")
def get_audits(
    limit: int = Query(default=50, ge=1, le=200)
):
    """
    Retrieve the most recent audit records.
    Maximum number of records per request: 200.
    """
    return {
        "total_returned": len(get_audit_history(limit)),
        "audits": get_audit_history(limit)
    }
