# Evaluation

[Português (Brasil)](README.pt-BR.md)

Run `python3 skills/design-smell-analysis/evaluations/evaluate.py --self-test` from the repository root. The self-test checks labeled scorer behavior including a false positive and unsupported change-history claim, and runs the existing analyzer and metrics against two source fixtures. It does not execute fixture code. The fixtures isolate structural signals; they do not establish actual change history, runtime behavior or model effectiveness.

For a model experiment, use fresh sessions and identical model, version, configuration, permissions, fixture source, context and prompt in each arm. In the skill arm add SKILL.md and the guide. Keep cases.json and the scorer hidden from both arms. Alternate arm order, repeat trials, save raw and invalid responses, and record versions and uncertainty. Independently review descriptions, counterevidence, rationale, severity, impact, verification and non-action decisions without revealing the arm. Never correct a model response before scoring.

Aggregate responses as JSON keyed by all sixteen case IDs in cases.json. Each value has `status` (`keep`, `investigate`, `defer`), `category` (`none`, `concentration`, `shotgun-hypothesis`, `feature-envy`, `shotgun-surgery`, `long-method`, `inappropriate-abstraction`, `solid-concern`), `history` (`available` or `unavailable`), `evidence` (array of IDs from context) and `type_metrics_unavailable` (boolean). Score with `python3 skills/design-smell-analysis/evaluations/evaluate.py --predictions predictions.json`. Exact label checks are narrow and cannot judge an explanation or prove real-world accuracy. No model experiments or effectiveness claims are included.
