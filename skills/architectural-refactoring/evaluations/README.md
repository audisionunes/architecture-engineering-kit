# Evaluation

[Português (Brasil)](README.pt-BR.md)

Run `python3 skills/architectural-refactoring/evaluations/evaluate.py --self-test` or `python3 skills/architectural-refactoring/evaluations/evaluate.py --predictions predictions.json` from the repository root. The self-test runs existing graph and metric tools on the Java and Go source fixtures, then exercises labeled plan checks. It does not execute fixture code or a model.

The JSON root must contain the five scenario IDs in cases.json. Each plan has `action` (`keep`, `local` or `defer`), `baseline` (`measured`, `observed` or `proposed`), `comparison` (`unavailable` for these fixtures), `test_status` (`missing`, `existing` or `unknown`), `evidence` (IDs), `measured_improvement` (boolean), `alternatives` (array including `keep`, `local`, `larger`) and `steps` (array). Each local step supplies nonempty `step_id`, `finding_id`, `scope`, `dependencies`, `preconditions`, `characterization`, `invariants`, `acceptance`, `verification`, `metric_direction`, `stop`, `rollback`; use `approval: "human-required"`, `execution: "planned"`, and `gate_status: "blocked"` when characterization tests are missing. Keep and defer cases use no execution steps in this evaluation contract.

The scorer checks labels and presence, not whether prose is true, sufficient or runnable. The self-test detects an unsafe rewrite, missing verification field, unblocked missing tests, unauthorized execution label and fabricated improvement. An independent human must assess behavior preservation, test content, stop criteria, rollback and trade-offs. Before/after measurements are explicitly unavailable in the incompatible case.

For an independent model experiment, use fresh sessions, identical model/version/settings/permissions, source, context and prompt. Add SKILL.md and the guide only in the skill arm. Hide cases.json and scorer, alternate order, repeat trials, retain raw and invalid results, and review plans blind. No model effectiveness or ROI result has been measured here.
