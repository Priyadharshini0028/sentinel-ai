# Sentinel AI
### Evidence-Driven AI Voice Agent Safety & Compliance Monitoring Platform

Sentinel AI is a transcript-based safety auditing platform designed to identify potentially unsafe or non-compliant statements made by AI voice agents.

It analyzes conversation transcripts using configurable policy rules, identifies potential violations, assigns severity levels, and stores audit results for later review.

> **Current scope:** This version analyzes text transcripts. It does not directly process audio or connect to live voice calls.

## 1. Problem Statement

Autonomous voice agents can generate potentially harmful statements, including requests for confidential credentials, unsupported financial guarantees, and misleading financial claims.

Sentinel AI provides a validation layer that audits agent transcripts against predefined safety policies and records evidence for human review.

## 2. Key Features

- Transcript-based policy violation detection.
- Three configurable safety policies.
- Severity classification: HIGH and CRITICAL.
- Agent-speaker attribution.
- Basic safety-warning and negation handling.
- Line-level evidence reporting.
- SQLite-based audit history.
- REST API built with FastAPI.
- React-based monitoring dashboard.
- Automated unit, API, and adversarial tests.
- Concurrent API performance benchmarking.

## 3. System Architecture

The application consists of four main components:

1. **React frontend:** Accepts transcripts and displays analysis results.
2. **FastAPI backend:** Validates requests and coordinates analysis.
3. **Policy detection engine:** Applies configured regular-expression rules and basic safety-context checks.
4. **SQLite audit store:** Persists conversation IDs, timestamps, statuses, and findings.

### Execution Flow

1. User submits a conversation transcript.
2. Frontend sends the transcript to the analysis API.
3. Backend validates the request.
4. Policy rules inspect agent statements.
5. Potential violations are collected with evidence and line numbers.
6. The result is stored in SQLite.
7. The frontend displays the analysis and findings.

## 4. Technology Stack

- Python 3.13
- FastAPI
- Pydantic
- SQLite
- React
- Vite
- JavaScript
- Pytest
- HTTPX

## 5. Project Structure

```text
YubiProject/
├── backend/
│   └── app/
│       ├── api/
│       ├── engines/
│       ├── services/
│       │   └── audit_store.py
│       └── main.py
├── frontend/
│   ├── src/
│   ├── package.json
│   └── package-lock.json
├── tests/
├── benchmarks/
├── data/
├── docs/
│   └── PERFORMANCE.md
├── README.md
└── SUBMISSION.md
```

## 6. Installation and Execution

### Prerequisites

- Python 3.13
- Node.js and npm
- Git

### Backend Setup

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install fastapi==0.115.12 starlette==0.46.2 "uvicorn[standard]" pydantic pytest httpx python-multipart
```

Start the backend:

```powershell
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

### Frontend Setup

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the frontend at:

http://localhost:5173

Backend API:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## 7. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application status |
| GET | `/health` | Health check |
| GET | `/api/v1/policies` | List configured policies |
| POST | `/api/v1/analyze` | Analyze a transcript |
| GET | `/api/v1/audits` | Retrieve audit history |

### Example Analysis Request

```json
{
  "transcript": "Agent: Please send your OTP to verify your account."
}
```

### Example Finding

A credential request should produce a POL002 finding with CRITICAL severity and supporting transcript evidence.

## 8. Testing

Run the complete automated test suite:

```powershell
pytest -q
```

The current test suite contains 22 passing tests.

## 9. Performance Evaluation

A local concurrent benchmark was performed with:

- 500 requests
- 10 concurrent workers
- 500 successful requests
- 0 failed requests
- Average latency: 80.670 ms
- p95 latency: 214.461 ms
- Throughput: 117.09 requests/second

Detailed results are available in `docs/PERFORMANCE.md`.

These measurements represent a local test environment and do not establish production-scale capacity.

## 10. Limitations and Future Work

- Current analysis is transcript-based, not direct audio processing.
- Policy detection relies on regular expressions and basic context checks.
- Sentence segmentation does not provide full natural-language understanding.
- Human review is required for final compliance decisions.
- Production deployment requires additional privacy, retention, authentication, and scalability controls.

## 11. Safety Disclaimer

A SAFE result means that no configured policy violation was detected. It does not guarantee that a conversation is completely safe or compliant.

Sentinel AI is an auditing aid and should not replace human oversight.