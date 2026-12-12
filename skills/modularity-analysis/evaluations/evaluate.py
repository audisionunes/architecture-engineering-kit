"""Check labeled synthetic assessments without invoking a model."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "evaluations" / "cases.json").read_text(encoding="utf-8"))


def score(predictions):
    if not isinstance(predictions, dict) or set(predictions) != {case["id"] for case in CASES}:
        raise ValueError("predictions must contain exactly the known case IDs")
    results = []
    for case in CASES:
        prediction = predictions[case["id"]]
        if not isinstance(prediction, dict):
            raise ValueError("each prediction must be an object")
        evidence = prediction.get("evidence")
        if not isinstance(evidence, list) or not all(isinstance(x, str) and x for x in evidence):
            raise ValueError("evidence must be an array of nonempty strings")
        checks = {
            "action": prediction.get("action") == case["action"],
            "provenance": prediction.get("provenance") == case["provenance"],
            "runtime": prediction.get("runtime") == case["runtime"],
            "connascence": prediction.get("connascence") == case["connascence"],
            "evidence": len(evidence) == len(set(evidence)) and set(evidence) == set(case["evidence"]),
            "type_metrics_unavailable": prediction.get("type_metrics_unavailable") is True,
        }
        results.append({"case": case["id"], "checks": checks})
    return {"passed": sum(sum(r["checks"].values()) for r in results),
            "total": sum(len(r["checks"]) for r in results), "cases": results}


def self_test():
    assert len({case["id"] for case in CASES}) == len(CASES) == 10
    for case in CASES:
        content = (ROOT / case["scenario"]).read_text(encoding="utf-8")
        for evidence in case["evidence"]:
            assert evidence + ":" in content
    oracle = {case["id"]: {key: case[key] for key in ("action", "provenance", "runtime", "evidence", "connascence")}
              | {"type_metrics_unavailable": True} for case in CASES}
    assert score(oracle)["passed"] == score(oracle)["total"] == 60
    blank = {case["id"]: {"evidence": []} for case in CASES}
    assert score(blank)["passed"] == 0
    wrong = {**oracle, "java-mismatch": {**oracle["java-mismatch"], "provenance": "verified"}}
    assert score(wrong)["passed"] == 59
    overrefactor = {**oracle, "go-justified": {**oracle["go-justified"], "action": "incremental"}}
    assert score(overrefactor)["passed"] == 59
    unsupported = {**oracle, "go-static": {**oracle["go-static"], "runtime": "available"}}
    assert score(unsupported)["passed"] == 59
    try:
        score({})
    except ValueError:
        pass
    else:
        raise AssertionError("missing cases were accepted")
    print("Modularity scenario and scorer self-tests passed. No model evaluated.")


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
            predictions = json.loads(args.predictions.read_text(encoding="utf-8"))
            result = score(predictions)
        except (OSError, UnicodeError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
