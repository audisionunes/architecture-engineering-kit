# Evaluation

[Português](README.pt-BR.md)

Four synthetic static cases: Java/Go each with one documented domain dependency violation and one compliant case. The scorer measures exact category/path/line matching; it does not assess severity, reasoning or every valid issue. The sample is intentionally small and cannot establish general effectiveness.

1. For each case, expose only its scope and policy to a fresh agent session, never cases.json, other fixtures, or expected findings. Record model/version, settings and permissions.
2. Baseline prompt: "Review these files for violations of the provided policy. Return only confirmed findings as JSON objects with category (domain-dependency), path relative to the skill directory, and line (1-based). Return [] if none." For the skill arm, additionally provide SKILL.md and review-guide.md. Keep all other settings fixed.
3. Repeat each arm at least three times with fresh sessions, alternate arm order, preserve raw outputs and normalize only the JSON envelope. Do not repair wrong findings. Record invalid responses separately.
4. Save one prediction file per run, keyed by all four case IDs, each value an array of findings. Score both arms using the same command. Compare precision, recall and invalid-output rate; report variation and cost if applicable.

Example shape (illustrative empty predictions, not an actual run):
```json
{"java-bad":[],"java-good":[],"go-bad":[],"go-good":[]}
```

```sh
python3 skills/architecture-review/evaluations/evaluate.py --self-test
python3 skills/architecture-review/evaluations/evaluate.py --predictions predictions.json
```

No model runs or performance results are included. Self-tests validate fixture line references and scoring behavior only. This evaluation does not compile Java or Go. Do not expose the oracle to the agent being evaluated.
