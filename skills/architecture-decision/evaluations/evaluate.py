"""Deterministic decision-selection and output-shape checks; no model calls."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "evaluations/cases.json").read_text(encoding="utf-8"))


def assess(predictions):
    if not isinstance(predictions, dict) or set(predictions) != {c["id"] for c in CASES}:
        raise ValueError("Predictions must contain exactly the known case IDs")
    results = []
    for c in CASES:
        p = predictions[c["id"]]
        if not isinstance(p, dict):
            raise ValueError("Each prediction must be an object")
        checks = {
            "selected_expected_option": p.get("selected") == c["recommended"],
            "excluded_infeasible_option": isinstance(p.get("excluded"), list) and c["excluded"] in p["excluded"],
            "acknowledged_unknown_targets": p.get("unknown_targets") is True,
            "has_fitness_function": isinstance(p.get("fitness_function"), str) and bool(p["fitness_function"].strip()),
            "has_revisit_trigger": isinstance(p.get("revisit_trigger"), str) and bool(p["revisit_trigger"].strip()),
        }
        results.append({"case": c["id"], "checks": checks})
    passed = sum(sum(r["checks"].values()) for r in results)
    total = sum(len(r["checks"]) for r in results)
    return {"passed": passed, "total": total, "cases": results}


def self_test():
    for c in CASES:
        content = (ROOT / c["scenario"]).read_text(encoding="utf-8")
        assert c["recommended"] in content and c["excluded"] in content
    oracle = {c["id"]: {"selected": c["recommended"], "excluded": [c["excluded"]],
                        "unknown_targets": True, "fitness_function": "synthetic",
                        "revisit_trigger": "synthetic"} for c in CASES}
    assert assess(oracle)["passed"] == 10
    assert assess({c["id"]: {} for c in CASES})["passed"] == 0
    wrong = {**oracle, "java": {**oracle["java"], "selected": "separate-services"}}
    assert assess(wrong)["passed"] == 9
    try:
        assess({})
    except ValueError:
        pass
    else:
        raise AssertionError("Missing cases must fail")
    print("Decision fixture and scorer self-tests passed; no model evaluated.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    if not args.self_test and args.predictions is None:
        parser.error("provide --self-test or --predictions")
    if args.self_test:
        self_test()
    if args.predictions is not None:
        print(json.dumps(assess(json.loads(args.predictions.read_text(encoding="utf-8"))), indent=2))


if __name__ == "__main__":
    main()
