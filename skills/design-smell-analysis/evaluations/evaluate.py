"""Check synthetic assessment labels and actual upstream graph integration."""

import argparse
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
CASES = json.loads((ROOT / "evaluations" / "cases.json").read_text(encoding="utf-8"))


def load_tool(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def score(predictions):
    if not isinstance(predictions, dict) or set(predictions) != {c["id"] for c in CASES}:
        raise ValueError("predictions must contain exactly the known case IDs")
    results = []
    for case in CASES:
        p = predictions[case["id"]]
        if not isinstance(p, dict) or not isinstance(p.get("evidence"), list) or not all(isinstance(x, str) for x in p["evidence"]):
            raise ValueError("each assessment must include an evidence array")
        checks = {
            "status": p.get("status") == case["status"],
            "category": p.get("category") == case["category"],
            "history": p.get("history") == case["history"],
            "evidence": sorted(p["evidence"]) == sorted(case["evidence"]),
            "type_metrics_unavailable": p.get("type_metrics_unavailable") is True,
        }
        results.append({"case": case["id"], "checks": checks})
    return {"passed": sum(sum(r["checks"].values()) for r in results),
            "total": sum(len(r["checks"]) for r in results), "cases": results}


def self_test():
    context = (ROOT / "examples" / "context.md").read_text(encoding="utf-8")
    for case in CASES:
        assert (ROOT / case["scope"]).is_dir()
        assert all(evidence in context for evidence in case["evidence"])
    oracle = {c["id"]: {k: c[k] for k in ("status", "category", "history", "evidence")}
              | {"type_metrics_unavailable": True} for c in CASES}
    assert score(oracle)["passed"] == score(oracle)["total"] == len(CASES) * 5
    blank = {c["id"]: {"evidence": []} for c in CASES}
    assert score(blank)["passed"] == 0
    false_positive = {**oracle, "go-good": {**oracle["go-good"], "status": "investigate", "category": "concentration"}}
    assert score(false_positive)["passed"] == len(CASES) * 5 - 2
    invented_history = {**oracle, "java-history": {**oracle["java-history"], "history": "available"}}
    assert score(invented_history)["passed"] == len(CASES) * 5 - 1

    for positive, negative, category in (
        ("java-envy-positive", "java-envy-negative", "feature-envy"),
        ("go-shotgun-positive", "go-shotgun-negative", "shotgun-surgery"),
        ("java-long-positive", "java-long-negative", "long-method"),
        ("go-abstraction-positive", "go-abstraction-negative", "inappropriate-abstraction"),
        ("java-solid-positive", "java-solid-negative", "solid-concern"),
    ):
        false_alarm = {**oracle, negative: {**oracle[negative], "status": "investigate", "category": category}}
        assert score(false_alarm)["passed"] == len(CASES) * 5 - 2
        missed = {**oracle, positive: {**oracle[positive], "status": "keep", "category": "none"}}
        assert score(missed)["passed"] == len(CASES) * 5 - 2
    history = (ROOT / "examples/go-shotgun-positive/change-history.txt").read_text(encoding="utf-8")
    assert len(history.splitlines()) == 3
    assert len((ROOT / "examples/go-shotgun-negative/change-history.txt").read_text(encoding="utf-8").splitlines()) == 1

    analyzer = load_tool("dependency_analyzer", REPO / "plugins/dependency-analyzer/analyzer.py")
    metrics = load_tool("architecture_metrics", REPO / "plugins/architecture-metrics/metrics.py")
    for case_id, checkout in (("java-bad", "java:checkout"), ("go-bad", "go:example.org/bad/checkout")):
        case = next(c for c in CASES if c["id"] == case_id)
        graph = analyzer.analyze(ROOT / case["scope"])
        result = metrics.measure(graph, "synthetic")
        item = next(p for p in result["packages"] if p["package"] == checkout)
        assert item["ce"] == 2 and item["abstractness"] is None and item["distance"] is None
        assert len([e for e in graph["edges"] if e["source"] == checkout]) == 2
    print("Design smell fixture and scorer self-tests passed. No model evaluated.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    if not args.self_test and args.predictions is None:
        parser.error("provide --self-test or --predictions")
    if args.self_test:
        self_test()
    if args.predictions:
        try:
            result = score(json.loads(args.predictions.read_text(encoding="utf-8")))
        except (OSError, UnicodeError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
