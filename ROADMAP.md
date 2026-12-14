# Roadmap

[Português](docs/pt-BR/roadmap.md)

Planned milestones, not release commitments.

| Milestone | Scope | Exit criteria |
|---|---|---|
| v0.1.0 Foundation | Docs, policies, contribution, CI, backlog | Foundation PR reviewed; CI passes; security settings verified |
| v0.2.0 Skills | Architecture review, decision, risk, domain boundaries, distributed systems | Five skills with examples and reproducible evaluations |
| v0.3.0 Harnesses | Java, Go, contracts, policy and CI | Passing and failing synthetic fixtures demonstrate enforcement |
| v0.4.0 Plugins | Dependencies, metrics, ADR registry, topology, diagrams | Read-only tools with documented schemas and tests |
| v1.0.0 Agentic engineering | Agent workflow, PR review, evaluation, examples, installation | End-to-end examples, documented limitations and release checklist |

See [GitHub Issues](https://github.com/audisionunes/architecture-engineering-kit/issues) for implementation tracking.

Lifecycle direction spans Design, Assess, Transform and Govern. [AEK-031](https://github.com/audisionunes/architecture-engineering-kit/issues/41) covers design workflows and [AEK-030](https://github.com/audisionunes/architecture-engineering-kit/issues/40) covers modernization. Product acceptance scenarios remain planned.

## Product priorities and MVP

The first usable release helps an agent assess synthetic legacy Java and Go repositories and produce an evidence-backed improvement backlog ranked by expected return. It captures deterministic metrics where supported, incremental plans with verification and rollback, fitness functions that detect regressions, and initial reproducible agentic productivity benchmarks. Greenfield design reuses the same knowledge and capabilities. See the [acceptance scenarios](docs/en/lifecycle-acceptance.md).

### P0 — Core engineering value

| Capability | Value and dependencies |
| --- | --- |
| Architecture Characteristics Analysis | Connect business objectives to prioritized, testable characteristics. Define this capability within [Design Workflow #41](https://github.com/audisionunes/architecture-engineering-kit/issues/41) to avoid duplicate scope. |
| Modularity Analysis [#36](https://github.com/audisionunes/architecture-engineering-kit/issues/36) | Interpret cohesion, coupling and granularity using graph and metrics evidence. |
| Dependency Analyzer [#17](https://github.com/audisionunes/architecture-engineering-kit/issues/17) | Produce reproducible graphs that support boundary and cycle findings. |
| Architecture Metrics [#18](https://github.com/audisionunes/architecture-engineering-kit/issues/18) | Provide reproducible, scoped measurements for baseline comparisons. |
| Component Design | Map responsibilities and dependencies to candidate components. Define its scope in [#41](https://github.com/audisionunes/architecture-engineering-kit/issues/41). |
| Design Smell Analysis [#37](https://github.com/audisionunes/architecture-engineering-kit/issues/37) | Turn observed structural signals into reviewable improvement candidates. |
| Architectural Refactoring [#38](https://github.com/audisionunes/architecture-engineering-kit/issues/38) | Translate findings into incremental, reversible plans. |
| Architecture Fitness Harness [#39](https://github.com/audisionunes/architecture-engineering-kit/issues/39) | Detect new violations against explicit policy and baselines. |

### P1 — Workflows and productivity

| Capability | Value |
| --- | --- |
| Agentic Readiness [#44](https://github.com/audisionunes/architecture-engineering-kit/issues/44) | Expose repository evidence that affects agent work. Begin with an explicitly limited assessment using available evidence. |
| Improvement ROI [#45](https://github.com/audisionunes/architecture-engineering-kit/issues/45) | Rank improvements using transparent directional estimates. Start with a minimal scoring slice before full refactoring and modernization are available. |
| Design Workflow [#41](https://github.com/audisionunes/architecture-engineering-kit/issues/41) | Compose requirements, decisions and reusable checks for new systems. |
| Modernization Workflow [#40](https://github.com/audisionunes/architecture-engineering-kit/issues/40) | Compose assessment, plans and regression evidence for existing systems. |
| Productivity Benchmark [#46](https://github.com/audisionunes/architecture-engineering-kit/issues/46) | Compare repeated equivalent tasks with recorded conditions and uncertainty. |

### Sequence and decision method

1. Establish synthetic Java and Go reference cases [#27](https://github.com/audisionunes/architecture-engineering-kit/issues/27), baseline review, and a minimal readiness and ROI assessment using explicitly supplied evidence and unknowns. Existing [#44](https://github.com/audisionunes/architecture-engineering-kit/issues/44) and [#45](https://github.com/audisionunes/architecture-engineering-kit/issues/45) list broader dependencies. The early slice uses available inputs and does not claim those dependencies are complete.
2. Build dependency graphs and scoped metrics, then modularity and smell analysis. Add characteristics and component design through #41.
3. Add refactoring plans and compose existing Java and Go harnesses, policy engine and CI gates into the fitness harness.
4. Integrate modernization and design workflows, then run the productivity benchmark with repeatable tasks and reported confounders. Earlier benchmark baselines may use limited synthetic tasks when available.

Use **(impact × frequency × confidence) / effort** as a decision aid. Use transparent low, medium and high ordinal estimates when measurements are absent, record their rationale, and avoid interpreting ordinal products as precise quantities. Consider human and agent productivity, maintenance effort, risk, reversibility and dependencies alongside the heuristic. Security, business constraints and prerequisites override the score. Do not invent financial return or measured productivity.

P2 covers advanced styles, distributed patterns, quanta, data topologies, cloud architecture and advanced risk analysis. Promote one when a concrete use case or dependency requires it. P3 covers leadership, negotiation, advanced team topology and career development, deferred until they address an immediate product need. Existing risk and boundary skills remain available.

This prioritization is AEK product strategy. It draws on the second edition's chapters 3–6 and 8 for modularity, characteristics, measurement and components, and chapters 2, 19, 21 and 27 for thinking, style choice, decisions and trade-offs. It does not attribute the priority ordering or quantitative claims to the authors. Existing skill evaluations test synthetic cases; model effectiveness and productivity remain unmeasured until experiments are recorded.

The [knowledge foundation](docs/knowledge/en/chapter-coverage.md) maps book concepts to capabilities and planned evaluation. See the [implementation gaps](docs/knowledge/en/gaps.md) and [style prompts](docs/knowledge/en/styles.md).

Architecture Metrics provides initial observed package coupling counts and instability from the Dependency Analyzer. Type-based and component metrics remain unavailable. See the [metrics guide](plugins/architecture-metrics/README.md).

Modularity Analysis provides an evidence-based review skill for existing and proposed structures. See [usage and limits](skills/modularity-analysis/README.md).

Design Smell Analysis provides evidence-based screening with synthetic Java and Go fixtures. See [usage and limitations](skills/design-smell-analysis/README.md).

Architectural Refactoring provides a planning-only skill for bounded, approved improvements. See [usage and limits](skills/architectural-refactoring/README.md).

The initial [Agentic Readiness Assessment](skills/agentic-readiness/README.md) uses supplied evidence and explicit unknowns; its scorer checks fixtures, not model effectiveness. The initial [improvement prioritization](skills/architecture-improvement-roi/README.md) uses supplied ordinal estimates and explicit constraints; it does not measure financial ROI. Benchmarking remains separate.

The initial [Architecture Design Workflow](skills/architecture-design-workflow/README.md) integrates characteristics and component design, with explicitly approved synthetic scaffolds. The modernization workflow remains a separate capability.

The initial [Architecture Modernization Workflow](skills/architecture-modernization-workflow/README.md) composes read-only evidence and approved synthetic before/after checks. Production execution and model effectiveness remain separately controlled and unproven.

The initial [Skill Evaluation Harness](harnesses/skill-evaluation/README.md) supports isolated synthetic tasks and reviewer-adjudicated comparisons. It does not run models or establish effectiveness; the fuller productivity experiment remains #46.

The approved [Java 25 compatibility prerequisite](harnesses/java-architecture/COMPATIBILITY.md) validates actual Java 17/21/25 source and bytecode before benchmark trials and distribution. It does not establish production or host compatibility.
