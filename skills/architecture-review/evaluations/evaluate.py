"""Score exact fixture findings; no model calls or third-party dependencies."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "evaluations/cases.json").read_text(encoding="utf-8"))


def key(finding):
    return finding["category"], finding["path"], finding["line"]


def score(predictions):
    if not isinstance(predictions, dict) or set(predictions) != {c["id"] for c in CASES}:
        raise ValueError("Predictions must contain exactly the known case IDs")
    tp = fp = fn = 0
    for case in CASES:
        expected = {key(f) for f in case["expected"]}
        actual = [key(f) for f in predictions[case["id"]]]
        unique = set(actual)
        tp += len(unique & expected)
        fp += len(unique - expected) + len(actual) - len(unique)
        fn += len(expected - unique)
    return {"tp": tp, "fp": fp, "fn": fn,
            "precision": tp / (tp + fp) if tp + fp else None,
            "recall": tp / (tp + fn) if tp + fn else None}


def self_test():
    for case in CASES:
        assert (ROOT / case["scope"]).is_dir()
        assert (ROOT / case["policy"]).is_file()
        for f in case["expected"]:
            source = (ROOT / f["path"]).read_text(encoding="utf-8").splitlines()
            assert "import" in source[f["line"] - 1]
            assert "infrastructure" in source[f["line"] - 1]
    oracle = {c["id"]: c["expected"] for c in CASES}
    assert score(oracle) == {"tp": 2, "fp": 0, "fn": 0, "precision": 1.0, "recall": 1.0}
    empty = {c["id"]: [] for c in CASES}
    assert score(empty)["fn"] == 2
    duplicate = {**oracle, "java-bad": oracle["java-bad"] * 2}
    assert score(duplicate)["fp"] == 1
    false_positive = {**oracle, "go-good": [{"category": "domain-dependency", "path": "examples/golang/good/domain/order.go", "line": 3}]}
    assert score(false_positive)["fp"] == 1
    print("Fixture and scorer self-tests passed; no model evaluated.")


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
        print(json.dumps(score(json.loads(args.predictions.read_text(encoding="utf-8"))), indent=2))


if __name__ == "__main__":
    main()
