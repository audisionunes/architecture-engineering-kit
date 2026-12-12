# Architectural Refactoring

[Português (Brasil)](README.pt-BR.md)

Modes: Assess, Design, Transform (planning). Ask an agent to read [SKILL.md](SKILL.md), the [planning guide](references/planning-guide.md) and the [plan template](templates/plan.md). Provide authorized source, requirements, contracts, tests and provenance. The skill plans only. Execution and target changes require explicit authorization.

See the [synthetic scenarios](examples/context.md) and [evaluation protocol](evaluations/README.md). From the repository root run `python3 skills/architectural-refactoring/evaluations/evaluate.py --self-test` with Python 3. The test uses existing Dependency Analyzer and Architecture Metrics on synthetic sources without executing those sources. Follow the [enterprise security gate](../../docs/en/enterprise-adoption-security.md).
