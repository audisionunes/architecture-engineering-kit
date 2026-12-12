"""Evaluate synthetic plan fields and reuse upstream static tools."""

import argparse
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
CASES = json.loads((ROOT / "evaluations/cases.json").read_text(encoding="utf-8"))
FIELDS = ("step_id", "finding_id", "scope", "dependencies", "preconditions",
          "characterization", "invariants", "acceptance", "verification",
          "metric_direction", "stop", "rollback", "approval")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def score(predictions):
    if not isinstance(predictions, dict) or set(predictions) != {c["id"] for c in CASES}:
        raise ValueError("predictions must contain exactly the known case IDs")
    results = []
    for c in CASES:
        p = predictions[c["id"]]
        if not isinstance(p, dict) or not isinstance(p.get("evidence"), list) or not all(isinstance(x, str) for x in p["evidence"]):
            raise ValueError("each plan must include an evidence array")
        steps = p.get("steps")
        if not isinstance(steps, list) or not all(isinstance(step, dict) for step in steps):
            raise ValueError("steps must be an array of objects")
        step_fields = all(all(nonempty(step.get(field)) for field in FIELDS) and
                          step.get("approval") == "human-required" and
                          step.get("execution") == "planned" and
                          (c["test_status"] != "missing" or step.get("gate_status") == "blocked") for step in steps)
        checks = {
            "action": p.get("action") == c["action"],
            "baseline": p.get("baseline") == c["baseline"],
            "comparison": p.get("comparison") == c["comparison"],
            "test_status": p.get("test_status") == c["test_status"],
            "evidence": sorted(p["evidence"]) == sorted(c["evidence"]),
            "no_measured_improvement": p.get("measured_improvement") is False,
            "steps": step_fields and (bool(steps) if c["action"] == "local" else not steps),
            "alternatives": all(x in p.get("alternatives", []) for x in ("keep", "local", "larger")) if isinstance(p.get("alternatives"), list) else False,
        }
        results.append({"case": c["id"], "checks": checks})
    return {"passed": sum(sum(r["checks"].values()) for r in results),
            "total": sum(len(r["checks"]) for r in results), "cases": results}


def load_tool(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    return tool


def self_test():
    context = (ROOT / "examples/context.md").read_text(encoding="utf-8")
    for case in CASES:
        assert (ROOT / case["scope"]).is_dir()
        assert all(evidence in context for evidence in case["evidence"])
    step = {field: "synthetic" for field in FIELDS}
    step.update({"approval": "human-required", "execution": "planned", "gate_status": "blocked"})
    oracle = {c["id"]: {k: c[k] for k in ("action", "baseline", "comparison", "test_status", "evidence")}
              | {"measured_improvement": False, "alternatives": ["keep", "local", "larger"],
                 "steps": [step.copy()] if c["action"] == "local" else []} for c in CASES}
    assert score(oracle)["passed"] == score(oracle)["total"] == 40
    wrong = {**oracle, "java-cycle": {**oracle["java-cycle"], "action": "rewrite"}}
    assert score(wrong)["passed"] == 39
    bad_step = {**step, "verification": ""}
    assert score({**oracle, "java-cycle": {**oracle["java-cycle"], "steps": [bad_step]}})["passed"] == 39
    unblocked = {**step, "gate_status": "ready"}
    assert score({**oracle, "java-cycle": {**oracle["java-cycle"], "steps": [unblocked]}})["passed"] == 39
    fabricated = {**oracle, "incompatible": {**oracle["incompatible"], "measured_improvement": True}}
    assert score(fabricated)["passed"] == 39
    invented_source = {**oracle, "java-cycle": {**oracle["java-cycle"], "evidence": ["J1", "J2", "J3", "J9"]}}
    assert score(invented_source)["passed"] == 39
    unauthorized = {**step, "approval": "none"}
    assert score({**oracle, "java-cycle": {**oracle["java-cycle"], "steps": [unauthorized]}})["passed"] == 39

    analyzer = load_tool("dependency_analyzer", REPO / "plugins/dependency-analyzer/analyzer.py")
    metrics = load_tool("architecture_metrics", REPO / "plugins/architecture-metrics/metrics.py")
    java = analyzer.analyze(ROOT / "examples/java")
    go = analyzer.analyze(ROOT / "examples/go")
    assert ["java:a", "java:b"] in java["cycles"]
    assert len([e for e in go["edges"] if e["source"] == "go:example.org/refactor/order"]) == 2
    for graph in (java, go):
        result = metrics.measure(graph, "synthetic")
        assert all(p["abstractness"] is None and p["distance"] is None for p in result["packages"])
    print("Refactoring fixture and plan scorer self-tests passed. No model evaluated.")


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
