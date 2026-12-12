# Go scenario: webhook ingestion

Synthetic requirements, not production measurements.

A Go webhook endpoint must acknowledge a request only after durable acceptance. Processing may be delayed. Hard constraints: acknowledgements must survive an immediate process crash, and the existing durable queue is available; no new infrastructure this quarter. Options:
- durable-queue: persist to the existing queue before acknowledging; process asynchronously.
- in-memory-buffer: acknowledge immediately after enqueueing into a process-local channel.

Priorities: durability, operational simplicity and duplicate handling. Actual latency and throughput targets are unknown. Propose fitness functions and a revisit trigger; do not invent numeric targets.
