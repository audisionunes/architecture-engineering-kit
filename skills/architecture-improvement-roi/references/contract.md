# Prioritization input and output contract (version 1)

The CLI accepts one bounded JSON file: `python3 skills/architecture-improvement-roi/prioritize.py --input INPUT.json`.
It emits JSON to stdout and does not read, execute or modify a target
repository. Input schema 1 has exactly `schema_version`, `reports` and
`candidates`. Arrays may be empty for a no-candidate result; IDs must be
unique. Unknown fields, duplicate JSON keys and malformed data fail with exit
2 and no partial JSON. Input uses the existing bounded, regular-file reader
(64 MiB); reports/candidates are limited to 1,000 each and output to 16 MiB.

Each report entry has:

- `id`, `repository`, `task_scope` and `convention` (strings).
- `report`: an unmodified version-1 readiness report accepted by
  [#44's validator](../../agentic-readiness/references/report-contract.md).
- `provenance`: `status` (`confirmed_by_caller`, `unverified`, or
  `unknown`) and `reference`. Confirmation is an assertion made outside
  the tool, not a verification performed by it.
- `comparability`: `status` with the same three values and `rationale`.
  Only callers who independently establish comparability should mark it
  confirmed. Otherwise candidates remain partitioned by report.

Each candidate has:

- `id`, `report_id`, `finding_id`: stable IDs; the finding must exist in
  the cited readiness report.
- `estimates`: exactly `impact`, `frequency`, `confidence` and
  `effort`, each with `level` (`low`, `medium`, `high`, `unknown`),
  `rationale` and `evidence_ids`. Non-unknown estimates require references
  to supplied readiness evidence; a reference is not proof that the judgment
  follows from it.
- `risk`: the same structure as one estimate, retained separately.
- `reversibility`: `status` (`reversible`, `partial`, `irreversible`,
  `unknown`), `rationale`, `evidence_ids`.
- `dependencies`: objects with `id`, `status` (`satisfied`, `pending`,
  `unknown`), `rationale`, `evidence_ids`.
- `constraints`: exactly `security` and `business`, each with `status`
  (`clear`, `blocked`, `unknown`), `rationale`, `evidence_ids`.
  Non-unknown risk, reversibility, dependency and constraint statements need
  references to supplied evidence.
- Nonempty `verification`, `next_experiment`, `keep` and `defer`
  descriptions. State approval and behavior-preservation prerequisites.

For a candidate to be ranked, evidence must be present, the report must be
`compatible_unverified`, the revision known, and provenance confirmed by the
caller. Unknown required estimates, risk, reversibility, prerequisites or
constraints yield `deferred`. Security/business vetoes, pending dependencies
and irreversible work yield `blocked`. Blocked and deferred items have null
rank and heuristic even when their arithmetic would be high. Caller claims and
referenced facts are not independently authenticated.

The only supported convention is `ordinal-low-medium-high-v1`, mapping low,
medium, high to 1, 2, 3. Unsupported conventions are deferred. Within each
group of equal declared task scope, workflow, convention, business purpose
and constraints, and only when comparability was caller-confirmed, ready
candidates are ordered by the exact fraction
`(impact × frequency × confidence) / effort`. Unconfirmed comparability
is partitioned by report. Group equality and caller confirmation do not prove
semantic comparability; inspect the evidence. Equal fractions receive the same
dense rank, with ID used only for stable display.

Output schema 1 contains `groups`, `no_candidates`, `financial_roi`
(`not calculated`) and limitations. Each candidate retains its supplied
estimates, constraints, dependencies and alternatives; a source report hash,
scope/revision and finding; cited supplied evidence; state, reasons, optional
exact heuristic fraction and rank. Hashes identify content, not origin.
The fraction is an ordinal decision aid, not a currency amount or measured
productivity. Review sensitivity and trade-offs; no automatic target changes
are performed.
