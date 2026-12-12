# Domain boundary guide

[Português (Brasil)](boundary-guide.pt-BR.md)

| Area | Evidence and review questions |
| --- | --- |
| Bounded contexts | Where does each business term or invariant have a consistent meaning? Compare workflows, decision records and ownership. Treat differing meanings as clues and check whether the project actually declares a boundary. |
| Dependency direction | Trace references from consumer to provider, including Java imports, module descriptors and injection bindings, or Go imports, `internal` packages and caller-owned interfaces. Check approved dependencies before calling a direction invalid. |
| Cross-domain coupling | Look for private model reuse, cycles, shared release obligations and coordinated migrations. Explain which changes propagate across the boundary and through which dependency. |
| Data ownership | Identify the authority for each invariant and the components permitted to write, read, migrate and publish the data. Inspect Java repository mappings, Go queries and migration ownership. Check projections and approved read access before reporting a violation. |
| Integration contracts | Find the approved interface, API or event schema and identify its producer and consumers. Check compatibility, error handling, timeouts and retries according to the contract and actual delivery guarantees. |

Bounded contexts can live inside one process or span several components. Use DDD concepts as questions when useful. A violation requires evidence against a project constraint, and a proposal for a new boundary needs its own rationale. Prefer an existing public contract or a local module boundary when it addresses the observed coupling.
