# Architecture Review Skill

[Português (Brasil)](README.pt-BR.md)

Status: experimental. Reviews Java and Go architecture against project-specific rules using evidence. Copy this entire directory into a skill location supported by your coding agent (consult its installed version's documentation), or explicitly ask the agent to read SKILL.md and review a specified diff. No installation or network access is required for manual use.

Example prompt: "Review this diff using skills/architecture-review/SKILL.md. Inspect the applicable ADRs and cite file locations. Do not edit code."

The skill is advisory; it does not enforce rules or guarantee correctness. See [evaluation instructions](evaluations/README.md) for fixtures and baseline comparison. Actual model effectiveness has not yet been measured.

Run fixture/scorer self-tests from the repository root:
```sh
python3 skills/architecture-review/evaluations/evaluate.py --self-test
```
