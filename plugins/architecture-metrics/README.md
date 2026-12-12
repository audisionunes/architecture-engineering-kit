# Architecture Metrics

[Português (Brasil)](README.pt-BR.md)

Modes: Assess, Govern. This offline Python 3 tool reads a JSON graph produced by the [Dependency Analyzer](../dependency-analyzer/README.md). It does not inspect or execute the target repository. Treat graph files and output as potentially sensitive. Follow the [enterprise security gate](../../docs/en/enterprise-adoption-security.md) and use an immutable snapshot in an approved isolated environment.

```sh
python3 plugins/dependency-analyzer/analyzer.py /path/to/snapshot > graph.json
python3 plugins/architecture-metrics/metrics.py graph.json --snapshot example-revision
python3 -m unittest discover -s plugins/architecture-metrics -p 'test_*.py'
```

Redirection writes the graph to the caller-selected path. Place it outside the target snapshot. The metrics tool reads graph.json and writes JSON to stdout.

## Definitions and evidence

A package is one Java or Go node from graph schema 1. Count distinct directed internal package pairs once, irrespective of imports or source files. Self edges are excluded by the graph contract. These are observed static imports, with the analyzer's lexical and build-configuration limitations. Unresolved imports, external dependencies and implicit or runtime relationships are absent. Results are partial observations, even when the unresolved list is empty. They do not establish complete compiler or runtime dependency graphs.

| Metric | Formula and interpretation | Required evidence and limitations |
| --- | --- | --- |
| Ca | Distinct in-scope packages importing this package. | Graph incoming edges. External and unresolved consumers are unavailable, so zero means none observed. |
| Ce | Distinct in-scope packages imported by this package. | Graph outgoing edges. External and unresolved imports are excluded. |
| I | Ce / (Ca + Ce). | Uses observed Ca and Ce. A zero denominator yields `null` with reason `zero_coupling`. |
| A | Abstract types / total types in a component or package. | `null` with reason `type_evidence_not_available`. Graph schema 1 has no reliable Java type classification or Go equivalent. Go interfaces and implicit implementations do not define a directly comparable shared type population. |
| D | Absolute value of A + I − 1. | `null` because A is unavailable. |

The book discusses modularity, coupling, abstractness, instability and distance in chapter 3, “Measuring Modularity” and “Distance from the Main Sequence”. Package-based counts, excluding external edges, missing-type handling and JSON fields are AEK implementation decisions. No universal thresholds or quality verdicts are implied. Dependency relationships are not necessarily component boundaries. Component and system-level metrics are unavailable because no component model or scope is supplied.

## Comparison and reproducibility

Supply a stable snapshot identifier such as a reviewed commit SHA. The tool records it without verifying it against a repository. The result includes the input graph schema version, SHA-256 of canonical JSON input, unresolved import count and analyzer limitations. Compare results only after checking matching analyzer version, graph schema, language/build assumptions, package scope and definitions. A different graph digest is expected when inputs change. Missing dependencies or changed coverage can invalidate comparisons. This tool does not retrieve or verify revisions.

Invalid schema, duplicate nodes or edges, malformed data and inputs above 64 MiB fail with exit code 2 and no partial JSON. The graph and result are held in memory. A successful run establishes arithmetic over the supplied graph and does not validate its completeness or attest to agent isolation.
