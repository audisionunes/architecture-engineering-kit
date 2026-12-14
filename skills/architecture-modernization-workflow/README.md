# Architecture modernization workflow

[Português (Brasil)](README.pt-BR.md)

Modes: Assess, Transform, Design, Govern. This brownfield workflow composes
existing architecture, readiness, prioritization and refactoring capabilities.
It supports a human-reviewed improvement backlog and small sustainable changes
while preserving business behavior. It does not replace host SDD,
orchestration, execution permissions or security controls.

## Read-only assessment

Start with the [skill](SKILL.md), then load the
[handoff contract](references/handoff-contract.md) and relevant
[guidance](references/modernization-guide.md). Supply business objectives,
requirements, invariants, constraints, existing tests, unknowns, a schema-2
graph and metrics, and #44/#45 evidence. The entry point reuses the existing
modularity verifier, readiness contract and ROI prioritizer. This MVP accepts
one nonempty language scope per assessment; assess mixed-language scopes
separately.

Every supplied readiness report and target design must declare the same
business constraints as the modernization input, using exact text (order does
not matter). Changed or missing constraints require review and refreshed
readiness/prioritization and design artifacts; mismatches are rejected even
with approval labels. Text equality cannot establish semantic compatibility.
Run the read-only entry point with:

~~~sh
python3 skills/architecture-modernization-workflow/assess.py --input INPUT.json
~~~

Exit 0 means a planning report was produced; 2 means invalid, incomplete or
incompatible input. The report contains evidence identities, readiness,
blocked/deferred and ranked candidates, target design, alternatives, risks,
decisions, ordered plan, approvals and expected checks. Actual functional and
architecture results are `not_run`; behavior is `not_verified`. Source
provenance, semantic applicability and approval labels need independent
verification. This command reads no target files and performs no target build,
execution or modification.

An [AEK-031 artifact](../architecture-design-workflow/references/artifact-contract.md)
or equivalent design can be supplied with a caller-reviewed applicability
record. Language, requirement IDs/statements and business constraints must
match. This structural check cannot establish semantic fit. The workflow may
also start with no target design and report that gap. Compare keep, local and
larger alternatives where meaningful; no architectural style is mandatory.

For a reproducible **planning-only** synthetic example:

~~~sh
MODERNIZATION_EVIDENCE_DIR="$(mktemp -d)"
python3 skills/architecture-modernization-workflow/evaluations/example_input.py --language go > "$MODERNIZATION_EVIDENCE_DIR/input.json"
python3 skills/architecture-modernization-workflow/assess.py --input "$MODERNIZATION_EVIDENCE_DIR/input.json" > "$MODERNIZATION_EVIDENCE_DIR/report.json"
python3 -m unittest discover -s skills/architecture-modernization-workflow/evaluations -p 'test_*.py'
~~~

Use `--language java` for the Java reference. The generator calls existing
read-only producers on the synthetic references; its ordinal estimates and
caller-confirmation flags are fixture assumptions, not measured ROI, verified
approvals or production evidence. Planning never modifies a target. Human
approval of the plan and a separate approval of execution are required before
any target change or build. Even when approval labels are supplied, the
assessment does not execute the plan.

## Explicit synthetic demonstration

Only after explicitly authorizing execution of the fixed synthetic examples in
approved isolation and reviewing the committed Go baseline expectation, run:

~~~sh
MODERNIZATION_REPORT_DIR="$(mktemp -d)"
python3 skills/architecture-modernization-workflow/evaluations/reviewer/verify_synthetic.py --language java --approve-synthetic > "$MODERNIZATION_REPORT_DIR/java.json"
python3 skills/architecture-modernization-workflow/evaluations/reviewer/verify_synthetic.py --language go --approve-synthetic --review-baseline > "$MODERNIZATION_REPORT_DIR/go.json"
~~~

The scripts accept no target path. They copy only fixed #27 reference files to
temporary directories, run their original functional tests before and after a
small local refactor, and check that the original test files are unchanged.
They record content identities, producer hashes, toolchain versions, metrics
and actual outcomes in JSON. They deliberately introduce functional and
architecture regressions in the temporary copies and require blocking
diagnostics. The Go path requires the separate `--review-baseline` assertion,
checks the [committed synthetic expected finding](evaluations/reviewer/go-baseline-expectation.json),
captures one temporary baseline, verifies resolution, blocks a new violation
and keeps unknown evidence incomplete. The flag is a caller assertion, not
authenticated human approval. No baseline is silently recaptured or relaxed.
Fixed dates apply only to this synthetic test; real enforcement requires a
trusted UTC clock and independently protected approvals and baseline.

Java runs the unchanged functional suite and the original test that **expects**
legacy violations before the change, then a separate passing ArchUnit rule
against the improved classes. The legacy negative-fixture assertion is not a
passing architecture gate. Java source metrics are lexical; Java finding-level
fitness ratchets and generic policy execution are unavailable. Go tests use
`GOPROXY=off`, `GOSUMDB=off`, `GOTOOLCHAIN=local` and `GOWORK=off`.
Java 17 and Maven require approved dependency provisioning; transitive artifact
hashes are not locked. No real target application is executed.

The Java example retains the original public infrastructure formatter for
compatibility and duplicates its implementation in the domain copy to remove
the forbidden dependency. The resulting duplication is remaining design debt,
not a recommendation for a production refactoring.

The demonstration implementation is in `evaluations/reviewer/`. **Exclude that
directory and its contents from future agent-visible benchmark task inputs.**
A full-repository context can expose it; the host must curate benchmark input.
See the [evaluation protocol](evaluations/README.md). These synthetic checks do
not establish production behavior, performance, financial ROI or model
effectiveness.

Use the [enterprise security gate](../../docs/en/enterprise-adoption-security.md),
approved isolation, explicit authorization and trusted provenance for real
projects. AEK does not replace the adopter's runtime or policy controls.
