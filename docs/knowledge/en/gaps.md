# Implementation audit and priorities

[Português](../pt-BR/gaps.md)

- Architecture Review supports evidence and boundary review. Its synthetic scorer does not validate chapter 3 modularity measures or chapter 8 component restructuring. Reuse planned #17, #18 and #36 for graph and metric evidence.
- Architecture Decision supports alternatives, constraints, ADRs and revisit triggers. Chapter 19 style-specific comparisons and chapter 21 decision timing need scenarios beyond the existing decision fixtures. Coordinate with #41.
- Architecture Risk Analysis has a register and deterministic fixtures. Chapter 22 risk storming is absent. Its unknown-likelihood policy differs from the conservative assumption described in the source audit. Evaluate both policies explicitly.
- Domain Boundary Review checks documented ownership constraints. Chapter 7 quantum analysis requires deployment and runtime evidence, which the current synthetic fixtures do not establish. Coordinate #20 and #41.

P0 priorities are modularity (#36), dependency graph (#17), metrics (#18), design smells (#37), refactoring (#38), fitness (#39), and characteristics and components through #41. P1 uses #44 and #45 for early readiness and directional ROI, and #40, #41 and #46 for integrated workflows and benchmarks. Style selection, patterns, quanta, cloud, data topology and advanced risk remain P2 unless required by a specific use case. Leadership, negotiation and advanced team topology remain P3.

The style prompts and coverage matrix identify intended evaluations. They do not demonstrate model effectiveness. Source review so far sampled chapter text and does not constitute a complete review of every page.
