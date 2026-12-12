# Architecture fitness harness

[Português (Brasil)](README.pt-BR.md)

Modes: Assess and Govern. This offline, read-only comparison consumes the
existing Go policy result and package metrics; it neither extracts
dependencies nor calculates metrics or executes target applications. It
complements the host's CI, SDD and agent runtime, and does not replace their
security controls. Run in an approved isolated environment; inputs and reports
may contain sensitive paths. No network or paid service is required.

## Evidence and contract

The input snapshot is a JSON object with these exact fields:

| Field | Meaning |
| --- | --- |
| `schema_version` | Integer 1. |
| `snapshot` | Caller-supplied immutable revision identifier, matching the metrics producer's `--snapshot`. Revisions normally differ between comparisons. |
| `scope` | Project-owned identifier for the same analysis boundary and configuration on both revisions. |
| `tools` | Object with nonempty `analyzer`, `metrics`, `policy`, `java` version identifiers, pinned by the adopter. |
| `policy` | Exact policy-engine input, including exceptions. |
| `policy_result` | Unmodified JSON output from the policy engine for that policy and graph. |
| `metrics` | Unmodified JSON output from the metrics producer for the same graph and revision. |
| `java` | Object of independently collected check evidence, described below; use `{}` when not required. |

Both producers must reference the same canonical graph hash and schema. The
policy result must match its policy hash. This harness requires graph and
metrics schema 2 with producer scope `go-production-java-all-lexical-v1`;
schema 1 is incompatible and old baselines must be recaptured after review.
The snapshot's project-owned `scope` remains a separate identifier.
Versions, measurement convention,
scope and policy rule semantics must match across snapshots. A hash identifies
bytes/values; it does not prove origin or authorization. Version identifiers,
scope and revision are assertions by the caller and require independent
verification. Validate producer exit codes before packaging evidence: policy 1
contains usable violation findings, while 2 means incomplete/error, never pass.
Failures without valid JSON cannot be packaged as valid output.

Use a project-owned ratchet configuration, for example:

```json
{
  "schema_version": 1,
  "scope": "example-scope",
  "metrics": [
    {"package": "go:example.org/project/domain", "metric": "ce", "direction": "non_increasing"}
  ],
  "exceptions": [],
  "java_checks": []
}
```

Allowed metrics are `ca`, `ce`, `instability`, `abstractness` and
`distance`; directions are `non_increasing` and `non_decreasing`.
Unavailable, null or missing selected metrics and a nonzero
`uncertain_import_count` produce incomplete results, never zero. Known
inventory-backed standard-library and declared-external imports remain in
the total unresolved count but do not by themselves make metric evidence
incomplete. Their classification does not prove package availability. The
policy rule still blocks potentially forbidden unresolved imports. Abstractness and distance are currently
unavailable from the existing producer. New and removed packages are reported;
a selected package missing in either snapshot makes its comparison incomplete.
Ratchets are project decisions, not universal quality thresholds.

The following illustrates packaging **already produced and independently
validated** files; replace identifiers and use the same approved source
snapshot and graph for both producers. This script writes outside the target:

```sh
python3 - <<'PY' > snapshot.json
import json
def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
print(json.dumps({
    "schema_version": 1, "snapshot": "revision-1", "scope": "example-scope",
    "tools": {"analyzer": "approved-analyzer-revision",
              "metrics": "approved-metrics-revision",
              "policy": "approved-policy-revision", "java": "approved-java-revision"},
    "policy": read("policy.json"), "policy_result": read("policy-result.json"),
    "metrics": read("metrics-result.json"), "java": {}
}))
PY
python3 harnesses/architecture-fitness/fitness.py baseline --snapshot snapshot.json --config ratchets.json > baseline-candidate.json
python3 harnesses/architecture-fitness/fitness.py evaluate --baseline baseline.json --current current.json --config ratchets.json --date "$(date -u +%F)"
```

See the [policy engine](../architecture-policy/README.md) and
[metrics producer](../../plugins/architecture-metrics/README.md) for their
commands and output contracts. Baseline capture is explicit; redirect only
after reviewing success, write outside the analyzed snapshot, and review and
protect the result as baseline.json before evaluating. Never overwrite an
existing baseline with an unreviewed capture. Capture rejects incomplete
policy results, uncertain evidence for selected metrics, missing or null
required metrics, and absent, invalid or non-passing required Java evidence.
Evaluation never updates it. Configuration excluding
exceptions is bound to the baseline; changing the scope, ratchets or required
Java checks requires explicit review and recapture. Changing policy rules or
tool versions is rejected. Policy exceptions and ratchet exceptions can
change only through the adopter's independently approved protected process.
The `--date` and policy-result date must agree; use a trusted UTC CI clock,
not a contributor-controlled date. Fixed dates are only for synthetic tests.

## Findings and exceptions

Finding identity is exact `rule_id`, source package and target package.
An unchanged or reduced evidence-file count is tolerated legacy debt when its
baseline finding was unsuppressed, or its upstream exception remains active; an
absent finding is resolved. A new edge or increased count of distinct evidence
files for the same edge is a violation. This observable count is not semantic
severity: changed content or replacement of one file by another is not detected
as worsening if the count does not increase. Source evidence and upstream
suppression details remain in the report.

If a baseline finding was suppressed by a temporary upstream exception and
the current finding is no longer suppressed, it is `authorization_lost`
and blocks even with unchanged or reduced evidence. Expiry or revocation does
not turn the temporary waiver into permanent baseline authorization.

To cover a new/worsened edge or lost authorization, a separately approved exact ratchet exception must have
`id`, `identity` (with `rule_id`, `source`, `target`),
`max_evidence_files`, `expires` (inclusive YYYY-MM-DD), `owner`,
`approval` and `rationale`. Its count limit must cover the current finding.
Upstream policy exceptions alone do not authorize new or worsened debt, or
replace separate authorization when a baseline waiver is lost.
The report retains both sets of exceptions and their decisions, including
expired and insufficient coverage. Approval labels are not proof of approval;
host controls must verify it independently. Incomplete evidence takes
precedence even with exceptions.

## Java and CI

Each required Java check is named in `java_checks`. The snapshot's `java`
object maps that name to `{"status":"pass|violation|incomplete",
"snapshot":"revision-1","scope":"example-scope","sha256":"..."}`, where the
digest identifies independently collected evidence from that scoped check.
Missing, malformed or mismatched evidence is incomplete; a failing required
check blocks. Only status is composed: no Java finding-level ratchet or generic
Java policy adapter exists. Synthetic reference success is not consumer
compliance. Host teams must run approved Java checks in their own isolated CI;
this harness never runs a target build.

Exit 0 means pass, 1 means violation, and 2 means incomplete or invalid input;
both 1 and 2 block. Invalid JSON, duplicate keys, unsupported schemas and
incompatible configuration fail closed. JSON comparison output records
provenance, all findings and exceptions, package changes and reasons.
Protect baseline, configuration, policy, exception approval, tools, clock,
workflow and evidence provenance from contributor changes. Set and verify
required branch checks in the host platform; this repository does not attest
adopter protections. See [quality-gate adoption](../architecture-gates/README.md)
and the [enterprise security gate](../../docs/en/enterprise-adoption-security.md).

## Verification and knowledge

```sh
python3 -m unittest discover -s harnesses/architecture-fitness -p 'test_*.py'
python3 harnesses/architecture-fitness/verify_java_integration.py
```

The first command generates synthetic Go repositories and runs the real analyzer,
metrics and policy CLIs; the second runs the synthetic Maven/ArchUnit reference
and expected-failure probe. Java requires Java 17 and Maven, with approved
dependencies provisioned as described in the Java reference. Tests do not
establish the compliance of a real project or measure agent effectiveness.

The rationale traces to Richards and Ford, *Fundamentals of Software
Architecture*, second edition, chapter 6: fitness functions and architectural
governance. The evidence-file ratchet, schemas and CI trust boundaries are
original AEK engineering choices, not claims that the book prescribes these
thresholds or a specific implementation. See the
[chapter coverage](../../docs/knowledge/en/chapter-coverage.md).
