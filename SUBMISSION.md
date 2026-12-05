# Sentinel AI — AI Voice Agent Safety & Invariant Verification

**Problem:** Problem 4 — AI Voice Agent Safety & Invariant Verification  
**Name:** Priyadharshini S
**College / Roll Number:** Madras Institute of Technology
**Roll Number:** 2023503554  
**GitHub Repository:** 	https://github.com/Priyadharshini0028/sentinel-ai
**Target Commit SHA:** bf3574477f7ffe652f8b3100f64fa6144fa8dac7

## 1. Problem Definition

Autonomous voice agents can make unsafe or misleading statements during customer interactions. Manually reviewing every conversation is impractical at high call volumes. Sentinel AI provides a transcript-based validation framework that checks conversations against configurable safety policies and records evidence for review.

## 2. Solution Approach and Trade-offs

The system accepts a conversation transcript, identifies relevant agent statements, evaluates them against policy rules, and returns a SAFE or FLAGGED result with evidence and recommendations. Audit results are stored for later inspection.

The implementation uses deterministic regular-expression rules rather than a trained machine-learning model. This makes decisions reproducible and explainable, but can miss paraphrases and context requiring deeper language understanding.

## 3. User Interface

A React dashboard allows an operator to enter a transcript, submit it for analysis, and inspect the result. Findings display the policy, severity, matching evidence, line number, and recommended action.

## 4. Architecture, Algorithms and Runtime

The frontend uses React and communicates with a Python FastAPI backend over HTTP. The backend currently implements transcript analysis and policy evaluation in `backend/app/main.py`. Pydantic validates request data. SQLite persists audit history through `backend/app/services/audit_store.py`, with write-ahead logging (WAL) and a busy timeout.

The configured rules detect:
- Unsupported financial guarantees.
- Requests for passwords, OTPs, or PINs.
- Misleading claims such as zero-risk or no-risk statements.

Transcript segments are checked against these rules, with targeted context handling for warnings and speaker identification.

## 5. Invariants, Concurrency and Edge Conditions

The system is designed to maintain these properties:
- Accepted analysis requests return structured results.
- Detected violations include a policy identifier and evidence.
- Customer statements are not automatically treated as agent violations.
- A warning must not suppress a separate violation later in the same transcript.
- Audit records preserve the analysis result and findings.

Automated tests cover policy detection, contextual warnings, multiple violations, line numbers, and audit API behavior. SQLite WAL mode and a busy timeout support concurrent database access but do not establish production-grade concurrency guarantees.

The latest full test run passed **22 automated tests**.

## 6. Quantitative Benchmarks

**Environment:** Windows 11, Python 3.13.17, FastAPI and SQLite.  
**Workload:** 500 requests with 10 concurrent workers, local single-process benchmark.

| Metric | Before | After |
|---|---:|---:|
| Successful requests | 500 | 500 |
| Failed requests | 0 | 0 |
| Average latency | 223.513 ms | 80.670 ms |
| p50 latency | 93.189 ms | 45.092 ms |
| p95 latency | 913.471 ms | 214.461 ms |
| p99 latency | 3513.654 ms | 836.580 ms |
| Throughput | 43.66 req/s | 117.09 req/s |

Measured throughput increased by approximately **168.1%**, and p95 latency decreased by approximately **76.5%** after SQLite connection-handling optimization and WAL mode. These are local observations, not production capacity guarantees.

## 7. Scalability and 10x Limits

At ten times the tested workload, a single application process and SQLite storage may become bottlenecks. Further work would include load-balanced API workers, a production database, queue-based asynchronous auditing, retention controls, monitoring, and distributed load testing. The current benchmark does not demonstrate support for 100,000 daily calls.

## 8. AI Assistance Audit Log

AI assistance was used during development and debugging. An initially suggested context-handling approach skipped an entire transcript line when it contained a safety warning. Testing exposed that this could hide a separate credential request later in the same line. The implementation was corrected to evaluate sentence-level segments, and a regression test was added to verify that a warning does not suppress a later violation. AI-generated suggestions were treated as hypotheses and checked against automated tests.