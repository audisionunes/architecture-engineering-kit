# Evaluation

[Português (Brasil)](README.pt-BR.md)

Run from the repository root with Python 3 and its standard library:

```sh
python3 skills/architecture-risk-analysis/evaluations/evaluate.py --self-test
python3 skills/architecture-risk-analysis/evaluations/evaluate.py --predictions predictions.json
```

Prediction JSON must contain exactly the keys `java` and `go`. Each value is a list of risk entries. Each entry has `id` (scenario risk ID), `impact`, `likelihood`, `confidence`, `evidence` (a list of evidence IDs), and nonempty `mitigation` and `verification` strings. Use `low`, `moderate`, `high`, or `unknown` for impact and likelihood. Use `low`, `moderate`, or `high` for confidence. The scorer reports results per case. In scoring mode, failed checks are reported in JSON. Invalid input exits nonzero.

In fresh sessions, compare an explicit request for a register and JSON with the same request plus the skill, matrix, and template. Keep the model, version, settings, permissions, and scenario fixed. Provide only the relevant scenario and JSON contract, keeping `cases.json` hidden. Alternate the order of the two groups, repeat runs, and retain raw and invalid outputs.

The scorer checks the risk ID set, expected ratings, evidence IDs, and presence of mitigation and verification text. Human reviewers must assess the reasoning, appropriateness of mitigations, and quality of verification steps. The two labeled scenarios provide limited coverage. Self-tests verify the scoring logic. This repository reports no experimental model results.
