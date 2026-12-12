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
