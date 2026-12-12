# Architecture risk analysis

[Português (Brasil)](README.pt-BR.md)

Use this skill to organize evidence, prioritize failure modes, and propose mitigations in Java and Go systems. Ask your agent to read [SKILL.md](SKILL.md) or install this directory in its supported skill location.

Use the [matrix](references/risk-matrix.md) and [risk register](templates/risk-register.md). The synthetic [Java](examples/java.md) and [Go](examples/golang.md) scenarios accompany the [evaluation protocol](evaluations/README.md).

From the repository root, run `python3 skills/architecture-risk-analysis/evaluations/evaluate.py --self-test` with Python 3. The self-test checks fixtures and the local scorer without running a model.
