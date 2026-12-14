# Experiment and result contract, version 1

This is a reviewer-side contract. The evaluator accepts one bounded JSON file;
it does not discover or execute agent outputs. All identities and outcomes are
caller assertions unless independently checked by the host. Include exact
versions and settings; do not put secrets into this public repository.

* `schema_version`: integer `1`.
* `protocol`: `id`, `identity`, `repeats` (1–50) and `cases` (1–50).
  `identity` is `sha256:` plus the SHA-256 of UTF-8 canonical JSON of the
  protocol *without* `identity`, using sorted keys, compact separators and
  Python's default ASCII escaping. The evaluator recomputes it.
* Each case has unique `id`, `language` (`java`/`go`), reviewer-owned `truth`
  IDs, `acceptance_identity`, and `inputs` with `baseline` and
  `skill-assisted` manifest identities. Input identity is SHA-256 of the
  canonical manifest object returned by `export.py`, using the same JSON
  convention. Acceptance identity identifies the independently protected
  acceptance bundle; the example hashes the exact `reviewer/acceptance.json`
  bytes. Hosts must verify the listed files and protect both manifest and tests.
* Each run supplies unique `id`, `case_id`, `condition`, zero-based `repeat`,
  `status` (`valid`, `invalid`, `excluded`), and `reason`. There may be one
  run per case/condition/repeat slot. Missing slots are reported explicitly.
* `metadata` has `model`, `tools`, `settings`, `permissions`, `revision`,
  `input_identity` and `artifact_identity`. The input must equal the declared
  condition identity; artifact and input identities use `sha256:` plus 64
  lowercase hex digits. Valid runs require known comparison metadata. Record
  exact versions, full settings and permission descriptions. Artifact hash
  identifies the externally saved output; the host must verify actual bytes.
* `claims` are bounded objects (`id`, `text`, `evidence`); use `unavailable`
  for missing evidence. Claims do not decide their own correctness.
* `adjudications` are separate reviewer records: `run_id`, `claim_id`,
  `verdict` (`match`, `false`, `unknown`), `truth_id` (only for match),
  `rationale` and `reviewer`. A match requires evidence and a known truth ID.
  Reviewers may match alternative valid evidence or different paths, but must
  document the reason. Duplicate matches to one truth count once as TP and
  subsequently as FP; a reviewer-marked false claim is FP. Missing or unknown
  adjudications are unscorable and do not count as FP. Unmatched truth is FN,
  even with unknown claims: review uncertainty before interpreting recall.
  No semantic correctness is inferred from exact paths or declared labels.
* `checks` contain `functional` and `architecture`, each with `status`
  (`pass`, `fail`, `unavailable`), `acceptance_identity` equal to the frozen
  case identity and nonempty `evidence`. These are reported, not verified test
  results. Verify actual execution, test hashes and diagnostics independently;
  unavailable evidence is not a pass. Do not accept weakened tests, graph-only
  deletion, or a legacy negative fixture as a passing behavior/fitness gate.
* `observations` contains textual `time`, `tokens`, `interventions`,
  `correctness` and `regressions`; explicitly write `unavailable` when absent.
  The harness does not calculate or claim productivity gains.

Precision is TP/(TP+FP), recall TP/(TP+FN); zero denominator is `null`.
Invalid/excluded runs have no scores and do not enter aggregates. Aggregate
only within the same case, condition and exact model/tools/settings/
permissions/revision context; compare conditions only when those contexts
match and the host has verified equivalent source/task inputs. Raw counts,
micro precision/recall, ranges and sample variance over defined per-run values
are reported; a single observation has no sample variance. These descriptive
statistics do not establish causality. Reviewer, task selection, runtime,
sampling, contamination and measurement gaps are potential confounders.
