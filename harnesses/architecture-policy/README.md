# Architecture Policy Engine

[Português (Brasil)](README.pt-BR.md)

Modes: Govern, Assess. This offline, read-only Python 3 tool evaluates a project-owned JSON policy against a production-scope Dependency Analyzer schema 2 graph by calling the existing [Go boundary check](../go-architecture/README.md). Schema 1 graphs are incompatible and produce incomplete results. The policy schema and report schema remain version 1. It does not execute target projects, policy commands or expressions, perform network access, replace the host's CI or agent runtime, or implement baseline and ratchet composition.

## Example

From the repository root in an approved isolated environment:

```sh
python3 plugins/dependency-analyzer/analyzer.py harnesses/go-architecture/fixtures/bad > graph.json
python3 harnesses/architecture-policy/engine.py --policy harnesses/architecture-policy/examples/go-policy.json --graph graph.json --date 2026-12-12
python3 -m unittest discover -s harnesses/architecture-policy -p 'test_*.py'
```

Write `graph.json` outside the target snapshot. The example reports the observed domain-to-infrastructure violation and exits 1. Input and output may contain sensitive paths and must remain within approved storage. The [enterprise security gate](../../docs/en/enterprise-adoption-security.md) requires the organization to provide and verify isolation, egress and credential controls.

## Policy schema 1

The root object has exactly `schema_version` (integer 1), `rules` (nonempty array, at most 100) and `exceptions` (array, at most 10,000). Unknown fields and versions fail validation. Rule IDs are unique and match the Go boundary check's ID convention. Each rule has exactly:

```json
{"id":"DOMAIN-001","kind":"go-import-boundary","language":"go",
 "source":"example.org/bad/domain","forbidden":"example.org/bad/infrastructure"}
```

The two values are nonempty Go package prefixes without `go:`. Exact packages and slash-separated descendants match. Duplicate scope pairs and identical source/forbidden scopes are rejected. Both scopes must have observed packages in the supplied graph. Unsupported rule kinds or languages, including Java rules, are rejected. The policy cannot contain executable code or commands.

An optional exception is an exact finding identity, not a pattern:

```json
{"id":"EX-1","rule_id":"DOMAIN-001","source":"go:example.org/bad/domain",
 "target":"go:example.org/bad/infrastructure","rationale":"migration",
 "owner":"team","approval":"review-123","expires":"2026-12-31"}
```

All fields are required. IDs and identities must be unique, the rule must exist and both exact packages must lie within that rule's scope. Wildcards, broad exceptions and duplicate findings are rejected. Rationale, owner and approval are nonempty references supplied by the caller; they do not prove authorization. The required `--date YYYY-MM-DD` makes expiry reproducible. For enforcement, derive this date from a trusted CI clock in a protected workflow using an agreed timezone such as UTC; do not accept a contributor-controlled date. An exception is valid through its expiry date. The output reports each as `applied`, `expired` or `unmatched`. Expired exceptions never suppress findings. Organizations must verify approval records separately.

## Results and failure precedence

Output schema 1 includes the explicit date, canonical SHA-256 hashes of the graph and policy, per-rule results, full observed finding identities and file evidence, suppression and exception IDs, exception audit records, upstream status and limitations. Original findings remain visible when excepted.

- Exit **0** is `pass`: no unsuppressed violation and no incomplete rule. The audit may contain excepted findings.
- Exit **1** is `violation`: at least one unsuppressed violation and no incomplete rule.
- Exit **2** is `incomplete` when any required rule lacks evidence, even alongside or after excepting violations. Invalid policy, invalid JSON, inaccessible input or tool failure also exits 2 with a diagnostic and no partial JSON.

Unknown or missing internal imports in the source scope are incomplete upstream. Inventory-backed standard-library and declared-external paths outside the forbidden direction are listed in `out_of_scope_imports`; they are not proof of package existence. Potentially in-scope unresolved imports, missing scopes or malformed graph evidence yield incomplete rule results. A policy exception never changes an incomplete result. Rules and findings are sorted deterministically. Checks remain subject to build tags, workspace and external-resolution limitations. A graph hash establishes input identity, not snapshot authenticity, authorization or completeness. Verify provenance independently.

## Java adapter contract

The ArchUnit project in [#12](../java-architecture/README.md) is a reference suite, not a generic policy executor. Java rules and external reports are unsupported by this engine. A future adapter must declare a schema version and rule ID, return `pass`, `violation` or `incomplete`, include exact source evidence and a stable finding identity, record tool/version and snapshot/scope provenance, distinguish missing or failed execution from a rule violation, and preserve limitations. It must not run an unapproved build. This is a proposed integration contract, not an implemented adapter.

The inputs are bounded to 64 MiB each by the reused file reader; resource cost also grows with the number of rules and graph edges. Do not concurrently replace files while reading; OS isolation is the security boundary. Chapter 6, “Governance and Fitness Functions”, in Richards and Ford, *Fundamentals of Software Architecture*, second edition, motivates automated architectural checks. This schema, exception mechanism and priority semantics are AEK implementation choices.
