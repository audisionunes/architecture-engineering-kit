# Readiness report contract (version 1)

The assessment is a compact JSON-compatible object for human review and
future #45 consumption. It is not a readiness score, ROI calculation or
authenticated attestation. Report schema version is independent of graph and
metrics schema versions.

- `schema_version`: integer 1.
- `scope`: `root` (relative path), `revision` (caller-supplied ID or
  `unknown`), `artifact_status` (`compatible_unverified`, `missing`
  or `incompatible`), `graph_identity` and `metrics_identity` (hash or
  `unknown`), `business_purpose`, affected `workflow` and a nonempty
  `constraints` list (use explicit unknowns when unavailable). A compatible
  pair is not proof of source provenance.
- `evidence`: objects with unique `id`, relative `path`, `artifact`
  identity, `scope` and observed `fact`. An empty list is valid if nothing
  was supplied. Do not use local absolute paths or secrets.
- `dimensions`: exactly `discoverability`, `modifiability`,
  `verifiability`, `context_efficiency` and `guardrails`. Each has
  `observation`, `evidence_ids`, `interpretation`, `counterevidence`
  (list), `confidence` (`low`, `medium`, `high`), `unknowns`
  (nonempty list) and `agent_performance` (`unknown` in this MVP).
- `findings`: objects with unique stable `id` matching `AR-...`,
  `dimension`, `classification` (`observed`, `hypothesis` or
  `unknown`), `evidence_ids`, bounded `candidate`, `workflow`,
  `business_constraint`, `verification`, `effort` and `risk`
  (each `low`, `medium`, `high` or `unknown`). Observed findings need
  evidence; hypotheses must remain labeled. Empty findings are valid.
- `strengths` and `limitations`: lists of nonempty strings; limitations
  must include unknowns and relevant scope constraints.
- `alternatives`: nonempty `keep` and `defer` descriptions.
- `disposition`: `investigate`, `keep` or `defer`; it is an
  evidence-based next action, not a severity or productivity score.
- `boundary_status`: `observed`, `unconfirmed` or `none`; a claimed
  violation requires both source evidence and an applicable documented rule.

Use paths and actual observations rather than placeholders when evidence is
available. Counterevidence may be an empty list when none was supplied, but
record that uncertainty. Do not list a test as executed unless run evidence
exists. Store sensitive reports only in an approved location. The deterministic
scorer validates a narrow subset of these requirements and case expectations;
it cannot verify every free-text claim or authenticate inputs.
