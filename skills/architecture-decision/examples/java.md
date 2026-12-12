# Java scenario: order processing

Synthetic requirements, not production measurements.

A Spring application processes an order and reserves stock in a single local relational database transaction. Hard constraints: keep order and stock changes atomic through the existing local transaction; no new distributed transaction mechanism; only one deployment unit may be operated this quarter. Options:
- modular-monolith: improve boundaries within the existing deployment and transaction.
- separate-services: deploy orders and stock independently and split their databases without a distributed transaction mechanism.

Priorities: maintainability and correctness. Actual latency and throughput targets are unknown. Propose evidence-based fitness functions and an observable revisit trigger; do not invent numeric targets.
