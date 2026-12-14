# Synthetic Go title scaffold

[Português (Brasil)](README.pt-BR.md)

This approved synthetic example is not a production architecture. Its
functional tests run with the local Go toolchain and no downloads:

```sh
GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOWORK=off go test ./...
```

After reviewing `policy.json`, use a trusted checkout of AEK to generate a
schema-2 production graph and evaluate the rule. Set `AEK_ROOT` to that
checkout and `DESIGN_EVIDENCE_DIR` to a directory outside this scaffold:

```sh
python3 "$AEK_ROOT/plugins/dependency-analyzer/analyzer.py" . > "$DESIGN_EVIDENCE_DIR/graph.json"
python3 "$AEK_ROOT/harnesses/architecture-policy/engine.py" --graph "$DESIGN_EVIDENCE_DIR/graph.json" --policy policy.json --date 2026-12-12
```

The fixed date is solely for this synthetic reproduction. Use a trusted UTC
clock for actual enforcement. The expected policy exit is 0 for this fixture;
unknown evidence exits 2 and a violation exits 1. Create or update a fitness
baseline only through the separately reviewed, explicit AEK fitness workflow.
See ADR-0001 and the AEK design workflow documentation for limitations.
