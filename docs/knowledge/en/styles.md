# Architecture styles

[Português](../pt-BR/styles.md)

The following original prompts summarize chapters 10–18. They are hypotheses to test against actual requirements rather than ratings.

| Style | Topology and data | Trade-off |
| --- | --- | --- |
| Layered (ch. 10) | Technical layers coordinate calls; a shared database is common | simple deployment and familiar separation versus cross-layer change |
| Modular monolith (ch. 11) | Business modules share one deployment and may share a database | cohesive changes and local calls versus coordinated release |
| Pipeline (ch. 12) | Filters pass intermediate data through pipes | replaceable stages versus format and ordering coupling |
| Microkernel (ch. 13) | A core loads extensions through contracts and a registry | extension flexibility versus a stable core contract |
| Service-based (ch. 14) | Coarse domain services often share a database | deployment flexibility versus shared data coordination |
| Event-driven (ch. 15) | Producers and consumers exchange events through infrastructure | independent reactions versus ordering and delivery uncertainty |
| Space-based (ch. 16) | Processing units use a distributed in-memory data grid | elastic processing versus consistency and recovery complexity |
| Orchestration-driven SOA (ch. 17) | An orchestration layer coordinates services with varying reuse | central coordination versus shared platform coupling |
| Microservices (ch. 18) | Independently deployed services own narrowly scoped capabilities and data | independent deployment versus distributed operational cost |

For each candidate, document its business fit, data ownership, cloud deployment and scaling costs, failure and recovery risks, governance checks and team ownership. For a new system, compare viable alternatives and prototype critical characteristics. For an existing system, establish a baseline, preserve behavior and data, and migrate incrementally after approval. These prompts require context-specific evidence and do not establish a universal ranking.

## Design and migration considerations

The considerations below are original AEK guidance. Assess suitability against business constraints and test the expected benefits for each candidate.

### Layered

Scale deployments around their actual bottlenecks; validate layer direction and changes that cross multiple layers. Teams can own capabilities across layers, with shared rules for common boundaries. Start with a small layer set and extract or consolidate layers only after measuring change friction.

### Modular monolith

Scale the whole process where needed. Enforce module APIs and data ownership even in a shared database. Teams can own modules while coordinating a common release. For migration, isolate a module behind an API before changing deployment boundaries.

### Pipeline

Size compute and buffers for each stage and measure backpressure. Govern schemas, ordering, error handling and replay. Teams can own stages if contract changes are coordinated. Migrate one transformation at a time using equivalent input/output tests.

### Microkernel

Separate core and plugin deployment assumptions and evaluate cloud isolation costs. Govern extension contracts, compatibility and failure containment. A platform team can own the core while feature teams own plugins. Extract a stable extension point before moving existing behavior.

### Service-based

Account for service deployment and shared database contention in cloud capacity. Govern schema ownership and cross-service queries. Teams can own coarse services while coordinating shared data changes. Extract a service incrementally and retain contract tests around existing consumers.

### Event-driven

Provision broker capacity, retention and recovery in the cloud. Govern event schemas, duplicate handling, delivery assumptions and observability. Producer and consumer teams coordinate contracts. Introduce events beside existing flows and reconcile outcomes before switching traffic.

### Space-based

Budget for memory, replication and recovery across failure zones. Govern data consistency, write-through behavior and restore tests. Teams need shared responsibility for grid operations. Before migration, test data volume and failure behavior with representative synthetic workloads.

### Orchestration-driven SOA

Measure orchestration availability and scaling costs in the cloud. Govern shared service contracts, orchestration changes and failure recovery. Teams must coordinate ownership of the orchestration layer and reused services. Migrate one process with contract and rollback tests.

### Microservices

Budget for per-service infrastructure, telemetry and network failures. Govern service contracts and data ownership without assuming distributed transactions are free. Teams need operational ownership of services and integration agreements. Extract a capability only after baseline, contract and data migration tests.
