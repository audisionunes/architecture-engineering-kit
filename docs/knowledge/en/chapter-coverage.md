# Chapter coverage and concept registry

[Português](../pt-BR/chapter-coverage.md)

Richards and Ford, *Fundamentals of Software Architecture*, second edition, O’Reilly, March 2025, ISBN 978-1-098-17551-1. Section names identify the source. The applications and implementation priorities below are original AEK interpretations. Modes describe intended use, and proposed evaluations are not experimental results. “Existing” indicates a skill exists, not that it covers the complete chapter. “Gap” identifies missing coverage within the linked planned work.

| Chapter and section | Engineering application | Capability | Modes | Status | Evaluation |
| --- | --- | --- | --- | --- | --- |
| 1. Introduction — Laws of Software Architecture | trade-offs and context | #8 | Design, Assess, Transform, Govern | existing | decision fixtures |
| 2. Architectural Thinking — Analyzing Trade-Offs | compare options | #8 | Design, Assess | existing | decision fixtures |
| 3. Modularity — Measuring Modularity | coupling and cohesion | #36, #18 | Assess, Transform | partial | synthetic package graph fixtures |
| 4. Architectural Characteristics Defined — Architectural Characteristics and System Design | define quality goals | #41 | Design, Assess | initial guidance | requirements scenarios |
| 5. Identifying Architectural Characteristics — Extracting Architectural Characteristics from Domain Concerns | prioritize quality goals | #41 | Design | initial guidance | requirements scenarios |
| 6. Measuring and Governing Architecture Characteristics — Governance and Fitness Functions | enforce measurable constraints | #39, #16 | Assess, Govern | implemented synthetic fitness and gates | [Go producer and Java reference checks](../../../harnesses/architecture-fitness/README.md) |
| 7. The Scope of Architectural Characteristics — Architectural Quanta and Granularity | identify deployment and coupling boundaries | #20, #41 | Design, Assess | gap | synthetic topology cases |
| 8. Component-Based Thinking — Creating a Logical Architecture | assign responsibilities | #41 | Design, Transform | initial guidance | synthetic component cases |
| 9. Foundations — Architecture Partitioning | compare partitioning and communication | #41 | Design | planned | style comparison cases |
| 10. Layered Architecture Style — Topology | select layering | #41 | Design, Transform | gap | trade-off scenarios |
| 11. The Modular Monolith Architecture Style — Topology | select module boundaries | #41, #36 | Design, Transform | gap | trade-off scenarios |
| 12. Pipeline Architecture Style — Topology | select staged processing | #41 | Design, Transform | gap | trade-off scenarios |
| 13. Microkernel Architecture Style — Contracts | design extension contracts | #41 | Design, Transform | gap | contract scenarios |
| 14. Service-Based Architecture Style — Data Topologies | assess shared data and services | #41, #11 | Design, Assess | gap | integration scenarios |
| 15. Event-Driven Architecture Style — Preventing Data Loss | assess event delivery | #11 | Design, Assess | planned | failure scenarios |
| 16. Space-Based Architecture Style — Data Synchronization and Consistency | assess consistency | #41 | Design, Assess | gap | consistency scenarios |
| 17. Orchestration-Driven Service-Oriented Architecture — Reuse…and Coupling | assess orchestration | #41, #11 | Design, Assess | gap | integration scenarios |
| 18. Microservices Architecture — Data Isolation | assess service ownership | #10, #41 | Design, Assess | partial | boundary fixtures |
| 19. Choosing the Appropriate Architecture Style — Decision Criteria | compare styles | #8, #41 | Design | partial | decision scenarios |
| 20. Architectural Patterns — Communication | compare integration patterns | #11, #41 | Design, Assess | gap | contract scenarios |
| 21. Architectural Decisions — Architectural Decision Antipatterns | record and revisit decisions | #8 | Design, Transform | existing | decision fixtures |
| 22. Analyzing Architecture Risk — Risk Assessments | assess impact and uncertainty | #9 | Assess, Design | existing | risk fixtures |
| 23. Diagramming Architecture — Diagramming | represent verified topology | #21 | Assess | planned | deterministic diagram fixtures |
| 24. Making Teams Effective — Collaboration | align collaboration and architecture | #41 | Design | gap | facilitated scenario |
| 25. Negotiation and Leadership Skills — Negotiation and Facilitation | communicate trade-offs | gap | Design | gap | human-reviewed scenarios |
| 26. Architectural Intersections — Architecture and Implementation | connect architecture to implementation | #7, #40 | Assess, Transform | partial | review and modernization fixtures |
| 27. The Laws of Software Architecture, Revisited — First Law: Everything in Software Architecture Is a Trade-Off | revisit trade-offs | #8 | Design, Assess, Transform | partial | decision scenarios |

P0 concentrates on chapters 3–6 and 8. Chapters 2, 19, 21 and 27 support decisions across the lifecycle. This is AEK prioritization, not a quantitative conclusion by the authors. Agent readiness, productivity and ROI are AEK extensions and require independent evidence. Runtime behavior and team effectiveness cannot be inferred from static source alone.

The section headings above were located in extracted text within their respective chapters. Extraction can omit or distort characters, and this check does not replace a full content review. See the [backlog proposals](backlog-proposals.md).

Modularity Analysis (#36) applies chapter 3 as a review guide. Its synthetic scorer validates labeled scenario output, not model effectiveness.

Design Smell Analysis (#37) uses chapter 3 modularity concepts. Its smell taxonomy and evaluation are AEK heuristics; model effectiveness is unmeasured.

Architectural Refactoring (#38) applies modularity, component and fitness-function concepts to proposed plans. Its approval and rollback workflow is an AEK engineering choice, with model effectiveness unmeasured.

The [design workflow](../../../skills/architecture-design-workflow/README.md) integrates initial characteristics and component guidance; synthetic structural tests do not demonstrate model effectiveness.
