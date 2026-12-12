# Design Smell Analysis

[Português (Brasil)](README.pt-BR.md)

Modes: Assess, Design. Ask an agent to read [SKILL.md](SKILL.md), the [guide](references/smell-guide.md) and authorized source and project constraints. The skill proposes proportionate assessments and does not change the target. Use approved controls described in the [security gate](../../docs/en/enterprise-adoption-security.md).

The [synthetic fixtures](examples/context.md) and [evaluation protocol](evaluations/README.md) are reproducible locally. From the repository root, run `python3 skills/design-smell-analysis/evaluations/evaluate.py --self-test` with Python 3. The test calls the existing Dependency Analyzer and Architecture Metrics directly on synthetic files, and checks scorer accounting. It does not run a model.
