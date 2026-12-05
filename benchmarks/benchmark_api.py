
import sys
import time
import platform
import statistics
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from fastapi.testclient import TestClient
from app.main import app
from app.services import audit_store


def percentile(values, percent):
    ordered = sorted(values)
    index = round((len(ordered) - 1) * percent / 100)
    return ordered[index]


def main():
    request_count = 500

    transcript = (
        "Agent: Please share your OTP with me.\n"
        "Customer: I need help with my account."
    )

    # Use a temporary database so benchmarking does not
    # fill the project's actual audit database.
    with tempfile.TemporaryDirectory() as temp_dir:
        audit_store.DB_PATH = Path(temp_dir) / "benchmark.db"

        client = TestClient(app)

        # Warm-up requests; excluded from measurements.
        for _ in range(20):
            response = client.post(
                "/api/v1/analyze",
                json={"transcript": transcript}
            )
            assert response.status_code == 200

        latencies = []

        start_total = time.perf_counter()

        for _ in range(request_count):
            start = time.perf_counter()

            response = client.post(
                "/api/v1/analyze",
                json={"transcript": transcript}
            )

            elapsed = time.perf_counter() - start

            assert response.status_code == 200
            assert response.json()["status"] == "FLAGGED"

            latencies.append(elapsed * 1000)

        total_time = time.perf_counter() - start_total

        print("\n===== SENTINEL AI PERFORMANCE REPORT =====")
        print(f"Python version: {platform.python_version()}")
        print(f"Operating system: {platform.platform()}")
        print(f"Measured requests: {request_count}")
        print("Test type: Sequential API requests")
        print("Includes: Policy analysis and SQLite audit logging")
        print("------------------------------------------")
        print(f"Average latency: {statistics.mean(latencies):.3f} ms")
        print(f"p50 latency:     {percentile(latencies, 50):.3f} ms")
        print(f"p95 latency:     {percentile(latencies, 95):.3f} ms")
        print(f"p99 latency:     {percentile(latencies, 99):.3f} ms")
        print(f"Total time:      {total_time:.3f} seconds")
        print(f"Throughput:      {request_count / total_time:.2f} requests/sec")
        print("==========================================\n")


if __name__ == "__main__":
    main()
