# Knowledge gaps and proposed acceptance criteria

[Português (Brasil)](../pt-BR/backlog-proposals.md)

These proposals extend existing issues. Their issue bodies have not been changed by this document. P0–P3 follow the [product roadmap](../../../ROADMAP.md). Each proposal calls for synthetic Java and Go scenarios, reproducible local verification, documented limitations, English and PT-BR documentation, and recorded experimental evidence before any claim of model effectiveness.

| Capability and priority | Existing scope and proposed acceptance criteria | Source and evaluation |
| --- | --- | --- |
| Architecture Characteristics Analysis — P0 | Extend #41 with elicitation of business goals, explicit and implicit characteristics, conflicts, measurable definitions and prioritized thresholds. Mark unknown thresholds as unknown. | Chapters 4–6, “Extracting Architectural Characteristics from Domain Concerns” and “Governance and Fitness Functions”. Evaluate conflicting synthetic requirements and fitness checks. |
| Component Design — P0 | Extend #41 to assign responsibilities and contracts to components, compare cohesive alternatives and propose incremental restructuring. Coordinate with #36 and #38. | Chapter 8, “Creating a Logical Architecture”. Evaluate new and existing synthetic systems with documented trade-offs. |
| Architecture Style Selection — P2, promoted when #41 needs it | Extend #41 and reuse #8 to compare multiple viable styles against business constraints, data, operations, cloud and teams. Record alternatives and revisit triggers. | Chapter 19, “Decision Criteria”. Evaluate scenarios with differing constraints and non-binary options. |
| Architecture Quantum Analysis — P2 | Extend topology work #20 with deployment independence, functional cohesion, coupling and communication evidence. Mark runtime and deployment gaps explicitly. | Chapter 7, “Architectural Quanta and Granularity”. Evaluate synthetic topologies with missing runtime evidence. |
| Architectural Patterns — P2 | Coordinate #11 and #41 around context, forces, integration contracts and consequences. Avoid duplicating the style catalog. | Chapter 20, “Communication”. Compare synthetic integration alternatives and failure behavior. |
| Risk Storming — P2 | Extend the existing risk skill #9 with collaborative identification, consensus and mitigation, preserving the distinction between unknown likelihood and conservative triage. | Chapter 22, “Risk Storming”. Evaluate synthetic disagreement, missing evidence and mitigation cases. |
| Architecture and Team Topologies — P3 | Extend #41 and #40 with team ownership, coordination costs, operational responsibilities and observed constraints. Avoid inferring organizational behavior from code. | Chapter 26, “Architecture and Team Topologies”. Use human-reviewed synthetic organizational scenarios. |

The existing P0 issues #17, #18, #36–#39 and P1 issues #40, #41, #44–#46 retain their responsibilities. Book concepts inform the proposals. The priority order, agentic readiness and ROI approach are AEK product choices.
