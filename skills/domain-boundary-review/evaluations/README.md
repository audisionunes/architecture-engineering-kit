# Evaluation

[Português (Brasil)](README.pt-BR.md)

From the repository root, run:

```sh
python3 skills/domain-boundary-review/evaluations/evaluate.py --self-test
python3 skills/domain-boundary-review/evaluations/evaluate.py --predictions predictions.json
```

## Protocol

1. In each session, supply only the [fixture policy](../examples/README.md), the relevant line-numbered source sample, and the JSON contract below. Preserve the sample's original path. Keep `cases.json` and expected answers out of the session.
2. In the baseline arm, request the review with the policy and JSON contract. In the skill-assisted arm, use the same request and add [SKILL.md](../SKILL.md) and the [boundary guide](../references/boundary-guide.md). Use fresh sessions, hold model, version, settings, permissions, and inputs constant, and alternate arm order across paired repetitions.
3. Preserve raw responses and record invalid JSON separately. Score valid responses without correcting them. Compare true positives, false positives, and false negatives by case and arm. Have a human review reasoning and proposed fixes without seeing which arm produced them.

## JSON contract

Combine responses under exactly `java-good`, `java-bad`, `go-good`, and `go-bad`. Each value is a list of confirmed violations. Use an empty list if no violation is supported. Each finding requires `category` (`data-ownership` for violations of the fixture rules), `rule` (policy rule ID), `path` (relative to the skill directory, using forward slashes), and `line` (one-based evidence line). Cite the SQL statement line for direct data access. Report risks and open questions separately for human review.

The scorer uses exact matching. A wrong evidence line can count as both a false positive and a false negative. Duplicates count as false positives. Precision and recall are `null` when their denominator is zero. The self-test verifies fixture evidence and score accounting. It makes no model calls and cannot assess explanation quality. Four synthetic snippets provide limited coverage, and no experimental model results are included.
