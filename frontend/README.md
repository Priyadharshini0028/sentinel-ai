# Sentinel AI — Voice Agent Safety & Invariant Verification

Sentinel AI is a transcript-based safety auditing platform designed to identify potentially unsafe or misleading statements made by AI voice agents. It provides deterministic policy checks, evidence-backed findings, and persistent audit history through a FastAPI backend and React dashboard.

> **Scope:** This implementation analyzes conversation transcripts. It does not directly process audio or monitor live voice calls.

## 1. Key Features

- Detects unsupported financial guarantees.
- Detects requests for passwords, OTPs, and PINs.
- Detects misleading financial claims such as zero-risk promises.
- Identifies the speaker associated with a potential violation.
- Reports policy ID, severity, evidence, line number, and recommendation.
- Stores audit results in SQLite.
- Provides a dashboard for submitting transcripts and reviewing results.
- Includes automated policy, adversarial, API, and audit tests.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Backend API | Python, FastAPI |
| Validation | Deterministic regular-expression policy rules |
| Data validation | Pydantic |
| Audit storage | SQLite with WAL mode |
| Frontend | React, Vite |
| Testing | pytest, FastAPI TestClient |
| API testing | HTTPX |

## 3. Architecture

```text
User
 |
 v
React Dashboard
 |
 v
FastAPI REST API
 |
 v
Transcript Analysis
 |
 v
Policy Rule Evaluation
 |
 v
Safety Findings
 |
 +------> API Response
 |
 v
SQLite Audit Store
 |
 v
Audit History API
 |
 v
React Dashboard
```

The backend evaluates transcript content against configured safety policies. Potential violations are returned with supporting evidence and stored in SQLite for later review.

## 4. Project Structure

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
│   │   ├── App.jsx
│   │   └── index.css
│   ├── package.json
│   └── package-lock.json
├── tests/
├── benchmarks/
├── data/
├── docs/
│   └── PERFORMANCE.md
├── requirements.txt
├── README.md
└── SUBMISSION.md
```

## 5. Setup and Installation

### Prerequisites

- Python 3.13
- Node.js and npm
- Git

### Backend

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Start the backend:

```powershell
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Backend health endpoint:

`http://127.0.0.1:8001/health`

Interactive API documentation:

`http://127.0.0.1:8001/docs`

### Frontend

Open a second terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open the dashboard at:

`http://localhost:5173`

## 6. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Health check |
| GET | `/api/v1/policies` | List configured policies |
| POST | `/api/v1/analyze` | Analyze a conversation transcript |
| GET | `/api/v1/audits` | Retrieve recent audit records |

### Example analysis request

```json
{
  "transcript": "Agent: Please share your OTP with me."
}
```

Send the request to:

`POST http://127.0.0.1:8001/api/v1/analyze`

A detected policy violation produces a `FLAGGED` result with evidence and severity information.

## 7. Running Automated Tests

From the project root, with the virtual environment activated:

```powershell
python -m pytest -v
```

The latest full test run completed with **22 passing tests**.

## 8. Performance Evaluation

The local concurrent benchmark and optimization results are documented in:

`docs/PERFORMANCE.md`

The recorded benchmark compares 500 requests using 10 concurrent workers before and after SQLite connection-handling and WAL optimizations.

These measurements are local benchmark results, not a guarantee of production capacity.

## 9. Safety and Limitations

- Detection is based on configured deterministic rules, not a trained machine-learning model.
- Context handling uses targeted checks and is not full natural-language understanding.
- A `SAFE` result means no configured policy was detected; it does not guarantee that a conversation is completely safe.
- Production deployment would require additional privacy controls, retention policies, authentication, monitoring, and load testing.
- The current implementation is a transcript auditing prototype, not a live voice-processing system.

## 10. Reproducibility

Python dependencies are pinned in `requirements.txt`. Frontend dependencies are locked in `frontend/package-lock.json`.

Use the installation and test commands above to reproduce the local setup and run the automated test suite.