# Architecture Engineering Kit

[Português (Brasil)](README.pt-BR.md)

An open-source, AI-native architecture engineering toolkit for Java and Go.

AEK is the engineering foundation of a broader product-oriented agentic engineering strategy. Leadership enablement is a separate prospective workstream outside the AEK MVP. See the [strategic record](https://github.com/audisionunes/architecture-engineering-kit/issues/52).

**Integration and prerequisites:** AEK complements existing agentic development platforms; it does not replace specification-driven development (SDD), coding agents, orchestration or LLM runtime harnesses. Adopters provide their own approved specification workflow, runtime, permissions, isolation and security controls. AEK provides specialized engineering knowledge, diagnostic tools and project-level architecture fitness checks, which are distinct from agent execution harnesses. Local assessment can be used independently where appropriate; agentic integration depends on supported extension points, permissions and validation. AEK does not require modification of an existing SDD workflow, nor claim compatibility with every platform. See the [strategic record (#52)](https://github.com/audisionunes/architecture-engineering-kit/issues/52) and [adoption security gate (#53)](https://github.com/audisionunes/architecture-engineering-kit/issues/53).

**Status:** pre-alpha. Features below are planned, not shipped.

**Enterprise use disclaimer:** AEK is an open-source, pre-alpha toolkit, not a certified security product or an agent isolation boundary. Before using it with corporate repositories or information, obtain your organization's authorization and review the exact version, executable components, agent runtime, model/provider and data flows. Use organization-approved controls for isolation, network access, authentication, authorization and data protection. Local-first does not mean offline. Do not expose proprietary code, credentials or data to unauthorized services. If required controls or evidence are missing, do not proceed. No guarantee of security or compliance is implied. See the [enterprise adoption security gate](docs/en/enterprise-adoption-security.md).

| Layer | Purpose |
|---|---|
| Skills | Evidence-based architectural reasoning for coding agents |
| Plugins | Tools for inspecting dependencies, decisions and topology |
| [Harnesses](harnesses/architecture-gates/README.md) | Deterministic architecture checks and reproducible agent evaluations |

Explore the [synthetic reference applications](reference-applications/README.md), the [agentic readiness assessment](skills/agentic-readiness/README.md) and [improvement prioritization](skills/architecture-improvement-roi/README.md).

Plan new systems with the [architecture design workflow](skills/architecture-design-workflow/README.md) and assess existing systems with the [modernization workflow](skills/architecture-modernization-workflow/README.md).

Use the [skill evaluation harness](harnesses/skill-evaluation/README.md) for reviewer-adjudicated comparisons; synthetic checks do not establish model effectiveness.

Start with the [roadmap](ROADMAP.md) and [contribution guide](CONTRIBUTING.md). See the [Java and Go architecture principles](docs/en/architecture-principles.md). Report vulnerabilities privately according to [SECURITY.md](SECURITY.md).

English is canonical; user-facing documentation must have a Brazilian Portuguese counterpart. The toolkit is designed for local-first use, without mandatory paid services. No proprietary code or data is accepted.

Licensed under Apache-2.0. Inspired by general architecture engineering principles, including those discussed in *Fundamentals of Software Architecture* by Mark Richards and Neal Ford; this is an independent project, not an official companion.

## Operating modes

- **Design** develops an architecture from business requirements and constraints.
- **Assess** diagnoses existing systems using evidence and deterministic metrics.
- **Transform** plans and executes approved incremental changes while preserving behavior, contracts and data integrity.
- **Govern** checks decisions continuously through fitness functions and CI quality gates.

Capabilities declare their supported modes. Choose architectural styles based on business purpose, evidence and trade-offs. Target application changes require explicit approval.
