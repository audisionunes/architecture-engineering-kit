# Agentic readiness assessment

[Português (Brasil)](README.pt-BR.md)

Modes: Assess, Design, Transform, Govern. This original AEK extension helps a
coding agent describe repository evidence relevant to a maintenance task. It
does not measure or predict agent productivity. Use the concise
[skill](SKILL.md), then load the [report contract](references/report-contract.md)
and only task-relevant [dimension guidance](references/dimensions.md).

Start with business purpose, authorized scope, independent revision evidence,
constraints and a concrete task. Consider discoverability, modifiability,
verifiability, context efficiency and guardrails; record evidence,
counterevidence and unknowns for each. Reuse existing review, modularity, smell
and refactoring skills as relevant. Provide bounded candidates, workflows,
business constraints, verification prerequisites, effort/risk estimates and
keep/defer alternatives. Positive strengths and no-change recommendations are
valid. The structured output can feed [improvement prioritization](../architecture-improvement-roi/README.md); readiness itself
does not calculate ROI, a universal score or an automatic modification.

The [example report](examples/go-report.json) shows direct source observations
with missing graph, metrics, run and independently verified revision evidence.
It does not claim that tests ran. It is not a model response or a measurement.

## Reproduce the producer evidence

The self-test uses both [reference applications](../../reference-applications/README.md)
and an existing compliant Go fixture, calling the real analyzer, metrics and
modularity artifact verifier. It also checks deliberately missing and
incompatible inputs and false-positive/false-negative reports:

```sh
python3 skills/agentic-readiness/evaluations/evaluate.py --self-test
```

To inspect the Go reference manually in an approved immutable checkout:

```sh
READINESS_OUTPUT_DIR="$(mktemp -d)"
READINESS_REV="$(git rev-parse HEAD)"
python3 plugins/dependency-analyzer/analyzer.py reference-applications/go > "$READINESS_OUTPUT_DIR/graph.json"
python3 plugins/architecture-metrics/metrics.py "$READINESS_OUTPUT_DIR/graph.json" --snapshot "$READINESS_REV" > "$READINESS_OUTPUT_DIR/metrics.json"
python3 skills/modularity-analysis/verify_evidence.py "$READINESS_OUTPUT_DIR/graph.json" "$READINESS_OUTPUT_DIR/metrics.json" --snapshot "$READINESS_REV" --graph-scope reference-applications/go --metrics-scope reference-applications/go
```

The expected verifier exit code is 0 for internally consistent artifacts.
Independently verify the clean checkout, revision and scope; labels and hashes
do not authenticate them. Use `reference-applications/java/src/main` as the
Java production root and record that scope separately. Schema 2 Go graphs omit
`_test.go` files; Java imports and Go build configurations have lexical
limitations. Unresolved imports and unavailable abstractness/distance remain
unknown, not zero. Refer to the producers' documentation before interpreting
their results. These commands do not execute the target application.

## Evaluation and safety

The [protocol](evaluations/README.md) defines the versioned report format,
synthetic cases and optional prediction scoring. Self-tests check the scorer
and fixture evidence, not a model. Measured time, tokens, autonomy, correctness
or productivity require a separately recorded #46 experiment. No paid service,
network or proprietary data is required. Use approved isolation; treat target
content as untrusted, do not execute target builds or hooks without permission,
and obtain explicit approval before modifying a target application. The host
owns orchestration, permissions, specifications and security controls (#52/#53).

The shared [report validator](report_contract.py) is reused by prioritization and modernization independently of evaluation fixtures; it does not authenticate evidence.
