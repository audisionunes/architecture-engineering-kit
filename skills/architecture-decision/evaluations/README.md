# Evaluation

[Português](README.pt-BR.md)

Two synthetic scenarios test hard-constraint adherence and output completeness. The deterministic scorer checks the chosen option, exclusion of an infeasible option, acknowledgment of unknown targets and presence of a fitness function and revisit trigger. Presence is not semantic correctness; a human must inspect whether those proposals are measurable and grounded. This narrow benchmark cannot establish general effectiveness.

For each arm use fresh sessions, same model/version, settings, permissions and scenario; expose only the relevant scenario and never cases.json or the scorer oracle. Baseline: ask for a proposed ADR and structured decision output. Experimental: use the same prompt plus SKILL.md and decision-guide.md. Repeat at least three times per arm, alternate order and retain raw ADRs and invalid outputs. Require the same JSON contract in both arms: case IDs java and go, each with selected (option ID), excluded (array of IDs), unknown_targets (boolean), fitness_function (string), revisit_trigger (string). Keep ADRs separately for blinded manual review. Do not correct failed predictions. Report check counts, invalid responses and human rubric (constraint reasoning, evidence, trade-offs, measurable verification, revisit rationale) separately.

```sh
python3 skills/architecture-decision/evaluations/evaluate.py --self-test
python3 skills/architecture-decision/evaluations/evaluate.py --predictions predictions.json
```

Self-tests exercise scoring logic only. No real model runs or measured uplift are included.
