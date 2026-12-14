# Modernization assessment and handoff contract

`assess.py --input INPUT.json` reads one bounded JSON object and emits a
version-1 planning report. It never executes target code or writes to a target.
The input uses the existing bounded regular-file reader; duplicate keys,
missing fields, incompatible evidence and unsupported schema return exit 2
without partial JSON. A successful exit means a report was produced, not that
an application change is approved or tests ran.

Input schema 1 contains:

| Field | Required content |
| --- | --- |
| `scope` | Relative `root`, known `revision`, `language` (`java`/`go`), and `graph_scope`/`metrics_scope` equal to the declared root. This MVP requires a nonempty single-language graph; assess mixed-language scopes separately. |
| `business` | Nonempty `objectives`, `requirements` (unique `id` and `statement`), `invariants`, `constraints`, `existing_tests`, and an explicit `unknowns` list. |
| `graph`, `metrics` | Actual schema-2 producer JSON. The existing modularity verifier checks their canonical graph hash, schema, caller-supplied revision, scope and package set. |
| `prioritization` | A complete input for the existing #45 prioritizer, containing #44 readiness reports and candidates. Each supplied readiness report's scope constraints must equal the modernization business constraints as an unordered set of exact strings. Scope, revision and compatible artifact identities must match the supplied graph and metrics. Missing/incompatible reports remain deferred according to #45. |
| `target_design` | `kind` is `aek-031`, `equivalent` or `none`; see below. |
| `alternatives` | `meaningful` boolean, `rationale`, and `options` with `kind`, `description`, `tradeoffs`. When meaningful, include `keep`, `local` and `larger`. |
| `risks`, `decisions` | Risk objects carry `id`, `classification` (observed/hypothesis/unknown), `statement`, `mitigation`, `report_id` and `evidence_ids`. Proposed decisions carry `id`, `status`, selected `option`, `rationale`, `report_id` and `evidence_ids`. Observed risks and proposed decisions require linked evidence. Empty lists require explicit business unknowns. |
| `plan` | Ordered steps with `id`, `candidate_id`, `finding_id`, `prerequisites`, `functional_acceptance`, `architecture_check`, `expected_metric_direction`, `rollback` and `stop_conditions`. Direction is `non_increasing`, `non_decreasing`, `unchanged` or `unknown`. |
| `approval` | Separate `plan` and `execution` objects, each with `status` (`proposed`/`approved`) and `reference`. An approved execution field requires an approved plan, applicable target, nonempty plan and ready candidates; the tool still does not execute. |

For `target_design.kind: aek-031`, provide the actual #41 artifact and
`applicability` with `status` (`applicable`, `unknown`, `incompatible`),
`scope_fit`, `business_fit` and a nonempty `tradeoffs` list. The existing
#41 validator is reused. For `equivalent`, use an artifact with `languages`,
`requirements` (ID and statement), `constraints`, `summary` and
`tradeoffs`, plus the same applicability object. Supplied requirement IDs
and statements must match and target constraints must equal the modernization
business constraints as an unordered set of exact strings; the target must support
the language. Applicability and approval are caller assertions, not
authenticated facts. For an independent entry without a target, use
`{"kind":"none","artifact":null,"applicability":null}`; the report says
`not_supplied`.

No semantic equivalence or conflict resolution is inferred from free text. A
changed, additional or omitted constraint requires the caller to review and
refresh the relevant readiness/prioritization and design artifacts before
resubmission. Equal text does not prove the constraints are complete or
mutually compatible; independent business review and execution approval remain
necessary. Mismatches are rejected even when approval labels are supplied.

Output contains the supplied scope/business context, graph and metrics hashes
and consistency checks, readiness reports, #45 backlog, target and
applicability status, alternatives, risks, decisions, ordered plan and
approval. Actual functional and architecture checks are `not_run` and
behavior is `not_verified`; expected directions remain in each plan step.
Remaining debt lists caller-classified observed candidates without asserting
that any change has occurred. The report records unknowns and limitations and is limited to 16 MiB.
Producer/target evidence, source identity and approval require independent
verification. Fixed synthetic examples do not establish runtime behavior or
model effectiveness.
