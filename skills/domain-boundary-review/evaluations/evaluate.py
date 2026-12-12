"""Score confirmed boundary violations against labeled source fixtures."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "evaluations/cases.json").read_text(encoding="utf-8"))


def finding_key(finding):
    if not isinstance(finding, dict):
        raise ValueError("Each finding must be an object")
    fields = [finding.get(name) for name in ("category", "rule", "path")]
    line = finding.get("line")
    if not all(isinstance(value, str) and value.strip() for value in fields):
        raise ValueError("category, rule, and path must be nonempty strings")
    if type(line) is not int or line < 1:
        raise ValueError("line must be a positive integer")
    return (*fields, line)


def counts(tp, fp, fn):
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
    }


def score(predictions):
    if not isinstance(predictions, dict) or set(predictions) != {case["id"] for case in CASES}:
        raise ValueError("Predictions must contain exactly the known case IDs")
    results = {}
    for case in CASES:
        case_id = case["id"]
        findings = predictions[case_id]
        if not isinstance(findings, list):
            raise ValueError(f"{case_id} must contain a list of findings")
        expected = {finding_key(finding) for finding in case["expected"]}
        actual = [finding_key(finding) for finding in findings]
        matched = expected.intersection(actual)
        results[case_id] = counts(len(matched), len(actual) - len(matched), len(expected - matched))
    totals = [sum(case[metric] for case in results.values()) for metric in ("tp", "fp", "fn")]
    return {"overall": counts(*totals), "cases": results}


def self_test():
    assert {case["id"] for case in CASES} == {"java-good", "java-bad", "go-good", "go-bad"}
    for case in CASES:
        lines = (ROOT / case["path"]).read_text(encoding="utf-8").splitlines()
        evidence_lines = [i for i, line in enumerate(lines, 1) if case["anchor"] in line]
        assert len(evidence_lines) == 1
        for policy in ("README.md", "README.pt-BR.md"):
            assert f"**{case['rule']} —" in (ROOT / "examples" / policy).read_text(encoding="utf-8")
        if case["id"].endswith("-bad"):
            assert case["expected"] == [{
                "category": "data-ownership", "rule": case["rule"],
                "path": case["path"], "line": evidence_lines[0],
            }]
        else:
            assert not case["expected"]
            assert all("billing.invoices" not in line and "inventory.stock" not in line for line in lines)

    oracle = {case["id"]: case["expected"] for case in CASES}
    assert score(oracle)["overall"] == counts(2, 0, 0)
    assert score({case["id"]: [] for case in CASES})["overall"] == counts(0, 0, 2)
    for language in ("java", "go"):
        good_case = next(case for case in CASES if case["id"] == f"{language}-good")
        bad_id = f"{language}-bad"
        finding = oracle[bad_id][0]
        false_alarm = {**finding, "path": good_case["path"], "line": 1}
        assert score({**oracle, good_case["id"]: [false_alarm]})["overall"] == counts(2, 1, 0)
        assert score({**oracle, bad_id: []})["overall"] == counts(1, 0, 1)
        assert score({**oracle, bad_id: [finding, finding]})["overall"] == counts(2, 1, 0)
        wrong_line = {**finding, "line": finding["line"] + 1}
        assert score({**oracle, bad_id: [wrong_line]})["overall"] == counts(1, 1, 1)
    print("Boundary fixtures and scorer self-tests passed. No model evaluated.")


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
            result = score(predictions)
        except (OSError, ValueError) as error:
            parser.error(str(error))
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
