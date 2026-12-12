# Go architecture harness

[Português (Brasil)](README.pt-BR.md)

Modes: Govern, Assess. This project-level check consumes production-scope schema 2 output from the [Dependency Analyzer](../../plugins/dependency-analyzer/README.md) to enforce an explicitly configured forbidden Go import direction. Schema 1 is rejected because test-scope counting differs. It uses Python 3's standard library, runs locally and offline, and never runs target code, builds or hooks. It complements an adopter's CI or agent harness; the host owns orchestration, specification, permissions and isolation. No specific host integration is certified.

## Run the synthetic example

From the repository root, using an approved isolated environment:

```sh
python3 plugins/dependency-analyzer/analyzer.py harnesses/go-architecture/fixtures/good > graph.json
python3 harnesses/go-architecture/check.py graph.json --rule-id DOMAIN-001 --source example.org/good/domain --forbidden example.org/good/infrastructure
python3 -m unittest discover -s harnesses/go-architecture -p 'test_*.py'
```

The redirection writes `graph.json` at the caller-selected location, outside the analyzed snapshot. The good fixture must produce `pass`. The test suite also generates the bad graph and expects `DOMAIN-001` to identify `domain/order.go`. It checks a quoted import false-positive trap, absent scopes, malformed inputs, unresolved imports, exit status and repeatability.

## Rule, output and limits

The command checks **one project-owned rule** per invocation. Both prefix arguments are Go import paths without `go:`; a prefix matches the exact package or descendants separated by `/`. Both scopes must contain at least one observed package. The example forbids domain-to-infrastructure imports. This is a fixture-specific policy, not a required style.

Output is deterministic JSON with `schema_version`, `status`, rule ID and prefixes, canonical graph SHA-256, violations with source package, target package and relative source file paths, unresolved imports in source scope, and input limitations. Exit **0** means no violation in the observed graph, **1** means a violation with no blocking unresolved imports, and **2** means incomplete evidence or invalid input/tool failure. Incomplete results still report any observed violations. Invalid input produces a diagnostic on stderr and no partial JSON. Inputs over 64 MiB, symbolic links as graph files, unsupported schemas, malformed entries, duplicate edges and missing scopes fail.

Unresolved unknown and missing internal imports from the source scope produce incomplete status. Inventory-backed standard-library and go.mod-declared external imports are retained in `out_of_scope_imports` without blocking only when their exact import path falls outside the forbidden prefix. A known import in the forbidden scope remains incomplete. Declarations and inventory do not prove package existence or compiler resolution. Segment boundaries are respected. A pass refers only to the observed lexical direction, not runtime or full build compliance.

## Scope and adoption

The included modules declare Go 1.22. The underlying analyzer does not check Go language versions or invoke the Go compiler. Its documented import syntax and module discovery limits apply. Go test files are excluded; build tags, OS/architecture selection, generated code, cgo, `go.work`, local replacements and external dependency resolution are not modeled. Inactive platform files can still be included. Imports are lexical observations, and supplied JSON is not authenticated or verified to come from the claimed snapshot. Confirm provenance, module metadata and scope independently. Cycle findings from the analyzer are outside this rule; the Go compiler rejects actual import cycles.

For an authorized project, select appropriate prefixes and a stable rule ID, obtain a graph from an immutable snapshot, and integrate the command and its exit status into existing CI. Preserve its restrictions on incomplete evidence. An organization must provide approved filesystem and network isolation, without inherited credentials, as described in the [enterprise security gate](../../docs/en/enterprise-adoption-security.md). File checks do not prevent every path-replacement race. Never run arbitrary target builds automatically.

The [ArchUnit Java harness](../java-architecture/README.md) analyzes compiled Java classes, while this Go example consumes source-level lexical evidence. Chapter 6, “Governance and Fitness Functions”, of Richards and Ford, *Fundamentals of Software Architecture*, second edition, informs automated verification. This particular rule and JSON contract are AEK choices. Policy engine #15, CI gates #16 and fitness composition #39 remain separate planned capabilities.
