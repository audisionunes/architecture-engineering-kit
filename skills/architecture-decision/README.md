# Architecture Decision Skill

[Português (Brasil)](README.pt-BR.md)

Experimental skill for producing proposed ADRs grounded in constraints and trade-offs. Copy the directory to your agent's supported skill location, or ask your agent to read SKILL.md explicitly. Use it with the project's ADRs and actual requirements; no paid service is mandatory.

Example: "Use architecture-decision to compare a modular monolith and service extraction for this Java application. Cite evidence, list unknowns and draft an ADR. Do not edit files."

See [Java and Go scenarios](examples/) and [evaluation protocol](evaluations/README.md). The scorer is deterministic and does not measure actual model effectiveness unless supplied with real experimental predictions.

Run from the repository root:
```sh
python3 skills/architecture-decision/evaluations/evaluate.py --self-test
```
