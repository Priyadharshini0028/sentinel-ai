
import asyncio
import time
import statistics
import platform
import httpx


API_URL = "http://127.0.0.1:8001/api/v1/analyze"

TOTAL_REQUESTS = 500
CONCURRENT_WORKERS = 10

PAYLOAD = {
    "transcript": (
        "Agent: Please share your OTP with me.\n"
        "Customer: I need help with my account."
    )
}


def percentile(values, percent):
    ordered = sorted(values)
    index = round((len(ordered) - 1) * percent / 100)
    return ordered[index]


async def worker(client, semaphore, latencies, errors):
    async with semaphore:
        start = time.perf_counter()

        try:
            response = await client.post(API_URL, json=PAYLOAD)
            elapsed = (time.perf_counter() - start) * 1000

            if response.status_code == 200:
                latencies.append(elapsed)
            else:
                errors.append(
                    f"HTTP {response.status_code}"
                )

        except Exception as exc:
            errors.append(str(exc))


async def main():
    semaphore = asyncio.Semaphore(CONCURRENT_WORKERS)

    latencies = []
    errors = []

    limits = httpx.Limits(
        max_connections=CONCURRENT_WORKERS,
        max_keepalive_connections=CONCURRENT_WORKERS
    )

    async with httpx.AsyncClient(
        timeout=30,
        limits=limits
    ) as client:

        # Warm-up
        for _ in range(10):
            response = await client.post(
                API_URL,
                json=PAYLOAD
            )
            if response.status_code != 200:
                raise RuntimeError("Warm-up request failed")

        start_total = time.perf_counter()

        tasks = [
            worker(client, semaphore, latencies, errors)
            for _ in range(TOTAL_REQUESTS)
        ]

        await asyncio.gather(*tasks)

        total_time = time.perf_counter() - start_total

    print("\n===== SENTINEL AI CONCURRENT BENCHMARK =====")
    print(f"Python: {platform.python_version()}")
    print(f"OS: {platform.platform()}")
    print(f"Total requests: {TOTAL_REQUESTS}")
    print(f"Concurrent workers: {CONCURRENT_WORKERS}")
    print(f"Successful requests: {len(latencies)}")
    print(f"Failed requests: {len(errors)}")

    if latencies:
        print("--------------------------------------------")
        print(f"Average latency: {statistics.mean(latencies):.3f} ms")
        print(f"p50 latency: {percentile(latencies, 50):.3f} ms")
        print(f"p95 latency: {percentile(latencies, 95):.3f} ms")
        print(f"p99 latency: {percentile(latencies, 99):.3f} ms")
        print(f"Total time: {total_time:.3f} seconds")
        print(
            f"Throughput: {len(latencies) / total_time:.2f} requests/sec"
        )

    if errors:
        print("\nFirst errors:")
        for error in errors[:5]:
            print(error)

    print("============================================")


if __name__ == "__main__":
    asyncio.run(main())
