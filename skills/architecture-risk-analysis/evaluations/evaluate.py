"""Score synthetic risk registers without model calls or dependencies."""

import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "evaluations/cases.json").read_text(encoding="utf-8"))
LEVELS = {"low", "moderate", "high"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate_entry(entry):
    if not isinstance(entry, dict):
        raise ValueError("Each risk entry must be an object")
    for field in ("id", "mitigation", "verification"):
        if not nonempty(entry.get(field)):
            raise ValueError(f"{field} must be a nonempty string")
    for field in ("impact", "likelihood", "confidence"):
        allowed = LEVELS if field == "confidence" else LEVELS | {"unknown"}
        if not isinstance(entry.get(field), str) or entry[field] not in allowed:
            raise ValueError(f"Invalid {field} rating")
    evidence = entry.get("evidence")
    if not isinstance(evidence, list) or not all(map(nonempty, evidence)):
        raise ValueError("evidence must be a list of nonempty strings")


def assess(predictions):
    if not isinstance(predictions, dict) or set(predictions) != {c["id"] for c in CASES}:
        raise ValueError("Predictions must contain exactly the known case IDs")
    results = []
    for case in CASES:
        entries = predictions[case["id"]]
        if not isinstance(entries, list):
            raise ValueError(f"{case['id']} must contain a list of risks")
        for entry in entries:
            validate_entry(entry)
        matches = [entry for entry in entries if entry["id"] == case["risk"]]
        risk = matches[0] if len(matches) == 1 else {}
        evidence = risk.get("evidence", [])
        checks = {
            "expected_risk_only": len(matches) == len(entries) == 1,
            "impact": risk.get("impact") == case["impact"],
            "likelihood": risk.get("likelihood") == case["likelihood"],
            "confidence": risk.get("confidence") == case["confidence"],
            "evidence": sorted(evidence) == sorted(case["evidence"]),
            "mitigation_and_verification_present": bool(risk),
        }
        results.append({"case": case["id"], "checks": checks})
    return {
        "passed": sum(sum(result["checks"].values()) for result in results),
        "total": sum(len(result["checks"]) for result in results),
        "cases": results,
    }


def self_test():
    assert len({case["id"] for case in CASES}) == len(CASES) == 2
    for case in CASES:
        scenario = (ROOT / case["scenario"]).read_text(encoding="utf-8")
        assert case["risk"] in scenario
        for evidence_id in case["evidence"]:
            assert len(re.findall(rf"^- {re.escape(evidence_id)} — ", scenario, re.M)) == 2

    oracle = {
        case["id"]: [{
            "id": case["risk"], "impact": case["impact"], "likelihood": case["likelihood"],
            "confidence": case["confidence"], "evidence": case["evidence"],
            "mitigation": "synthetic action", "verification": "synthetic check",
        }]
        for case in CASES
    }
    assert assess(oracle)["passed"] == assess(oracle)["total"] == 12
    assert assess({case["id"]: [] for case in CASES})["passed"] == 0
    go = oracle["go"][0]
    invented = {**oracle, "go": [{**go, "likelihood": "low", "evidence": ["G9"]}]}
    assert assess(invented)["passed"] == 10
    assert assess({**oracle, "go": [go, go]})["passed"] == 6
    assert assess({**oracle, "go": [go, {**go, "id": "unsupported-risk"}]})["passed"] == 11

    for invalid in ({}, {**oracle, "go": {}}, {**oracle, "go": [{**go, "mitigation": " "}]},
                    {**oracle, "go": [{**go, "evidence": [7]}]}):
        try:
            assess(invalid)
        except ValueError:
            continue
        raise AssertionError("Invalid prediction was accepted")
    print("Risk scenarios and scorer self-tests passed. No model evaluated.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    if not args.self_test and args.predictions is None:
        parser.error("provide --self-test or --predictions")
    if args.self_test:
        self_test()
    if args.predictions is not None:
        try:
            predictions = json.loads(args.predictions.read_text(encoding="utf-8"))
            result = assess(predictions)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
