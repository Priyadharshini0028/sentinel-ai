# Sentinel AI — Performance Evaluation

## Test Environment
- OS: Windows 11
- Python: 3.13.17
- Requests: 500
- Concurrent workers: 10
- Backend: FastAPI + SQLite
- Database journal mode: WAL
- Test type: Local concurrent API benchmark

## Results

| Metric | Before optimization | After optimization |
|---|---:|---:|
| Successful requests | 500 | 500 |
| Failed requests | 0 | 0 |
| Average latency | 223.513 ms | 80.670 ms |
| p50 latency | 93.189 ms | 45.092 ms |
| p95 latency | 913.471 ms | 214.461 ms |
| p99 latency | 3513.654 ms | 836.580 ms |
| Total time | 11.452 s | 4.270 s |
| Throughput | 43.66 req/s | 117.09 req/s |

## Analysis

After optimizing SQLite connection handling and enabling WAL mode, measured throughput increased by approximately 168.1%, from 43.66 to 117.09 requests per second.

Average latency decreased by approximately 63.9%, while p95 latency decreased by approximately 76.5%.

Both benchmark runs completed 500 requests with zero failures.

## Limitations

These results represent a local, single-process benchmark with 10 concurrent workers. They do not establish production capacity for 100,000 daily calls. Further testing is required under burst traffic, multiple processes, sustained workloads, and larger transcript sizes.
Benchmark results are measurements from this local environment and may vary with hardware, operating system, database state, and workload.

## Correctness

The optimized implementation passed all 22 automated tests in the latest full test run.
