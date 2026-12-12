# Dependency Analyzer

[Português (Brasil)](README.pt-BR.md)

Modes: Assess. A standard-library Python 3 tool reads a local snapshot and emits a deterministic JSON graph. No target project commands, hooks, network connections or build tools are invoked.

```sh
python3 plugins/dependency-analyzer/analyzer.py /path/to/snapshot
python3 -m unittest discover -s plugins/dependency-analyzer -p 'test_*.py'
```

## Boundary and output

The selected directory defines scope. Recursion excludes `.git`, `vendor`, `node_modules`, symbolic-link files and directories, and Windows junction directories when supported by Python. Go package identities use the nearest `go.mod` module path and the source directory. Java package identities come from package declarations. Nodes are packages, including isolated packages. One directed edge represents a distinct source-to-target package pair, regardless of the number of source files or imports. Its evidence lists distinct relative file paths. Cycles are strongly connected components of two or more packages. Self imports are excluded. Sort order is stable and output paths use forward slashes.

Output includes `schema_version`, sorted `nodes`, `edges`, `cycles`, `unresolved_imports` and `limitations`. Unresolved imports include external and unsupported imports. Absence of an edge is not evidence that a dependency does not exist. An edge indicates a lexical import reference, not a verified compiler resolution or runtime dependency. Java names are interpreted as package plus final class name only when that package exists in the scan. Static and wildcard imports remain unresolved. Nested types, implicit same-package references, fully qualified type references, reflection, generated code and module/build metadata are outside coverage.

Go imports are matched to directories in scanned modules. Build tags, platform constraints, generated files, cgo, test-package separation and Go workspace or replace semantics are not evaluated. An import can appear even when excluded from a particular build. Java and Go parsers recognize a limited syntax and are not compilers. Comments, string and character literals, Java text blocks and Go raw strings are masked before finding declarations. Unsupported lexical forms and malformed source can still cause missed or extra matches. Verify findings against source and build configuration. Unsupported import declarations and missing package declarations or Go modules fail the scan. Default-package Java is unsupported. Read failures, invalid UTF-8, duplicate Go module paths, files larger than 2 MiB, more than 20,000 eligible files, more than 64 MiB total, more than 100,000 encountered filesystem entries or more than 10,000 encountered directories (including the root) fail with exit code 2 and no JSON. Entry and directory limits include non-source entries and excluded directories themselves. Contents of excluded directories are not traversed.

## Security and limits

Scanning is read-only and never executes repository code. Symlinks are skipped and files are checked before and after opening where supported. Filesystem checks do not provide a sandbox or prevent all concurrent path replacement races. Analyze an immutable snapshot under organization-approved OS filesystem and network isolation, with no inherited credentials, as described by the [enterprise security gate](../../docs/en/enterprise-adoption-security.md). Block use when required isolation is unavailable. Output can disclose source paths and import names.

The graph and evidence are held in memory. Work increases with source size, files, imports and edges, and sorting adds overhead. The 1,000-file synthetic test exercises traversal and a 3,000-node test exercises cycle detection; neither is a production performance guarantee. Scope and counts reflect files discovered, not all language semantics. This approach supports later architecture metrics but does not calculate them. Related concepts are described in Richards and Ford, *Fundamentals of Software Architecture*, second edition, chapters 3 and 8.
