# Evaluation

[Português](README.pt-BR.md)

Run `python3 skills/modularity-analysis/evaluations/evaluate.py --self-test` or `python3 skills/modularity-analysis/evaluations/evaluate.py --predictions predictions.json` from the repository root. No network or paid dependencies are required.

For each of the ten scenario IDs in `examples/`, supply an object with `action` (`keep`, `incremental` or `defer`), `provenance` (`verified`, `mismatch` or `unverified`), `runtime` (`available` or `unavailable`), `connascence` (`static`, `dynamic` or `unknown`), `evidence` (array of cited evidence IDs) and `type_metrics_unavailable` (boolean). Each action describes the proportionate next step, not permission to change code. Output all ten IDs at the top level. The scorer checks exact labels and evidence identifiers. Missing or extra evidence fails that check.

To compare baseline and skill-assisted work, use fresh sessions, identical model, version, settings, permissions, scenario and JSON contract. Provide the same base request in both arms and add SKILL.md and the guidance in the assisted arm. Do not expose cases.json or the scorer. Alternate order, repeat trials, preserve raw and invalid responses, and report them separately. Have a blinded reviewer assess source reasoning, connascence, severity, trade-offs, verification and proposed changes. Presence of labels does not establish sound reasoning. These small synthetic cases and scorer self-tests do not measure model effectiveness.
