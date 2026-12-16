# Dependency Analyzer

[Português (Brasil)](README.pt-BR.md)

Modes: Assess. A standard-library Python 3 tool reads a local snapshot and emits a deterministic JSON graph. No target project commands, hooks, network connections or build tools are invoked.

```sh
python3 plugins/dependency-analyzer/analyzer.py /path/to/snapshot
python3 -m unittest discover -s plugins/dependency-analyzer -p 'test_*.py'
```

## Boundary and output

The selected directory defines scope. Recursion excludes `.git`, `vendor`, `node_modules`, symbolic-link files and directories, and Windows junction directories when supported by Python. Go package identities use the nearest `go.mod` module path and the source directory. Java package identities come from package declarations. Nodes are packages, including isolated packages. One directed edge represents a distinct source-to-target package pair, regardless of the number of source files or imports. Its evidence lists distinct relative file paths. Cycles are strongly connected components of two or more packages. Self imports are excluded. Sort order is stable and output paths use forward slashes.

Graph schema 2 declares scope `go-production-java-all-lexical-v1`: Go `_test.go` files are excluded before parsing, including external test packages and test-only packages. The output records their count, module/require metadata, the inventory version, sorted nodes, edges, cycles, classified unresolved imports and limitations. Internal resolved imports appear as edges; unresolved Go imports are `internal-unresolved`, `stdlib`, `declared-external` or `unknown`, each with source files and applicable classification evidence. Java unresolved imports remain separately identified. Schema 1 is incompatible and must be regenerated; do not compare old and new counts as equivalent.

Standard-library classification uses the bundled offline inventory of Go 1.23.12 source package directories at [Go commit dd8b7ad9268c2fbde675132a41b4e4da02eef94d](https://github.com/golang/go/tree/dd8b7ad9268c2fbde675132a41b4e4da02eef94d/src), Go project BSD-3-Clause license. The list is derived from directories containing non-test `.go` files under `src`, excluding `cmd`, `internal`, `vendor`, `testdata`, underscore-prefixed directories and `builtin`. Inventory membership indicates a source-tree package, not availability for the target toolchain or platform. Newer, internal and otherwise omitted packages remain unknown. No-dot paths alone do not establish standard-library identity.

For external classification the nearest module's supported `require` declaration supplies a module prefix and `go.mod` evidence; path prefixes match on slash boundaries. This does not prove that a package exists, is installed or is resolved by a build. Unsupported require syntax fails closed. Go workspaces, replacements, build tags and platform selection are not resolved. Absence of an edge is not evidence that a dependency does not exist. An edge is a lexical import, not a verified compiler or runtime dependency. Java static and wildcard imports remain unresolved; nested types and implicit references are not type-resolved.

Go imports are matched to scanned module directories. Build tags, platform constraints, generated files, cgo and workspace or replace semantics are not evaluated. An import can appear even when excluded from a particular build. Java and Go parsers recognize limited syntax and are not compilers. Comments and literals are masked before finding declarations. Unsupported forms and malformed source can still cause missed or extra matches. Verify findings against source and build configuration. Unsupported imports or require declarations, missing packages or modules and default-package Java fail the scan. Read failures, invalid UTF-8, duplicate Go module paths, analyzed files larger than 2 MiB, more than 20,000 eligible files, more than 64 MiB total, more than 100,000 encountered filesystem entries or more than 10,000 encountered directories (including the root) fail with exit code 2 and no JSON. Excluded test files still count toward discovery and total-byte limits. Entry and directory limits include non-source entries and excluded directories themselves. Contents of excluded directories are not traversed.

Synthetic Java 17/21/25 language checks are documented in the [compatibility matrix](../../harnesses/java-architecture/COMPATIBILITY.md). Java 25 module-import declarations and compact source files are unsupported and fail with exit 2 and no partial graph. Explicit imports in the tested records, sealed types and patterns are lexical observations only; implicit dependencies remain unavailable.

## Security and limits

Scanning is read-only and never executes repository code. Symlinks are skipped and files are checked before and after opening where supported. Filesystem checks do not provide a sandbox or prevent all concurrent path replacement races. Analyze an immutable snapshot under organization-approved OS filesystem and network isolation, with no inherited credentials, as described by the [enterprise security gate](../../docs/en/enterprise-adoption-security.md). Block use when required isolation is unavailable. Output can disclose source paths and import names.

The graph and evidence are held in memory. Work increases with source size, files, imports and edges, and sorting adds overhead. The 1,000-file synthetic test exercises traversal and a 3,000-node test exercises cycle detection; neither is a production performance guarantee. Scope and counts reflect files discovered, not all language semantics. This approach supports later architecture metrics but does not calculate them. Related concepts are described in Richards and Ford, *Fundamentals of Software Architecture*, second edition, chapters 3 and 8.
