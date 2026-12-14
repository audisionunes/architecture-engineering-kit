"""Score reviewer-adjudicated external runs; never executes a model or target."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import statistics
import sys

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("aek_policy", ROOT / "harnesses/architecture-policy/engine.py")
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)
SHA = re.compile(r"^sha256:[0-9a-f]{64}$")
CONDITIONS = ("baseline", "skill-assisted")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 4096


def digest(value):
    return isinstance(value, str) and bool(SHA.fullmatch(value))


def keys(obj, expected, label):
    if not isinstance(obj, dict) or set(obj) != set(expected):
        raise ValueError("invalid " + label)


def evaluate(data):
    keys(data, ("schema_version", "protocol", "runs", "adjudications"), "experiment")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("unsupported schema")
    protocol = data["protocol"]
    keys(protocol, ("id", "identity", "cases", "repeats"), "protocol")
    if not nonempty(protocol["id"]) or not digest(protocol["identity"]):
        raise ValueError("missing protocol identity")
    frozen = {k: value for k, value in protocol.items() if k != "identity"}
    canonical = json.dumps(frozen, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    if protocol["identity"] != "sha256:" + hashlib.sha256(canonical).hexdigest():
        raise ValueError("protocol identity mismatch")
    if type(protocol["repeats"]) is not int or not 1 <= protocol["repeats"] <= 50:
        raise ValueError("invalid repeat count")
    if not isinstance(protocol["cases"], list) or not 1 <= len(protocol["cases"]) <= 50:
        raise ValueError("invalid cases")
    cases = {}
    for case in protocol["cases"]:
        keys(case, ("id", "language", "truth", "acceptance_identity", "inputs"), "case")
        if (not nonempty(case["id"]) or case["id"] in cases or case["language"] not in ("java", "go")
                or not digest(case["acceptance_identity"]) or not isinstance(case["truth"], list)
                or len(case["truth"]) > 200 or any(not nonempty(x) for x in case["truth"])
                or len(set(case["truth"])) != len(case["truth"])):
            raise ValueError("invalid case definition")
        keys(case["inputs"], CONDITIONS, "condition inputs")
        if any(not digest(value) for value in case["inputs"].values()):
            raise ValueError("invalid input identities")
        cases[case["id"]] = case
    if not isinstance(data["runs"], list) or len(data["runs"]) > 5000:
        raise ValueError("invalid runs")
    if not isinstance(data["adjudications"], list) or len(data["adjudications"]) > 100000:
        raise ValueError("invalid adjudications")
    decisions = {}
    for decision in data["adjudications"]:
        keys(decision, ("run_id", "claim_id", "verdict", "truth_id", "rationale", "reviewer"), "adjudication")
        if (not all(nonempty(decision[k]) for k in ("run_id", "claim_id", "rationale", "reviewer"))
                or decision["verdict"] not in ("match", "false", "unknown")
                or (decision["verdict"] != "match" and decision["truth_id"] is not None)):
            raise ValueError("invalid reviewer adjudication")
        key = (decision["run_id"], decision["claim_id"])
        if key in decisions:
            raise ValueError("duplicate adjudication")
        decisions[key] = decision
    seen_runs, slots, results, used = set(), set(), [], set()
    for run in data["runs"]:
        keys(run, ("id", "case_id", "condition", "repeat", "status", "reason", "metadata", "claims", "checks", "observations"), "run")
        if (not nonempty(run["id"]) or run["id"] in seen_runs or run["case_id"] not in cases
                or run["condition"] not in CONDITIONS or type(run["repeat"]) is not int
                or not 0 <= run["repeat"] < protocol["repeats"] or run["status"] not in ("valid", "invalid", "excluded")
                or not nonempty(run["reason"])):
            raise ValueError("invalid run")
        slot = (run["case_id"], run["condition"], run["repeat"])
        if slot in slots:
            raise ValueError("duplicate run slot")
        slots.add(slot)
        seen_runs.add(run["id"])
        meta = run["metadata"]
        keys(meta, ("model", "tools", "settings", "permissions", "revision", "input_identity", "artifact_identity"), "metadata")
        if (any(not nonempty(meta[k]) for k in ("model", "tools", "settings", "permissions", "revision"))
                or meta["input_identity"] != cases[run["case_id"]]["inputs"][run["condition"]]
                or not digest(meta["artifact_identity"])):
            raise ValueError("incomplete metadata")
        if run["status"] == "valid" and any(meta[k].strip().lower() in ("unknown", "unavailable")
                                             for k in ("model", "tools", "settings", "permissions", "revision")):
            raise ValueError("valid run requires known comparison metadata")
        keys(run["checks"], ("functional", "architecture"), "checks")
        for check in run["checks"].values():
            keys(check, ("status", "acceptance_identity", "evidence"), "check")
            if (check["status"] not in ("pass", "fail", "unavailable") or not nonempty(check["evidence"])
                    or check["acceptance_identity"] != cases[run["case_id"]]["acceptance_identity"]):
                raise ValueError("missing or changed acceptance evidence")
        keys(run["observations"], ("time", "tokens", "interventions", "correctness", "regressions"), "observations")
        if any(not nonempty(v) for v in run["observations"].values()):
            raise ValueError("record unavailable observations explicitly")
        if not isinstance(run["claims"], list) or len(run["claims"]) > 200:
            raise ValueError("invalid claims")
        truth = set(cases[run["case_id"]]["truth"])
        matched, claim_ids = set(), set()
        tp = fp = unknown = 0
        for claim in run["claims"]:
            keys(claim, ("id", "text", "evidence"), "claim")
            if any(not nonempty(claim[k]) for k in claim) or claim["id"] in claim_ids:
                raise ValueError("invalid or duplicate claim")
            claim_ids.add(claim["id"])
            key = (run["id"], claim["id"])
            decision = decisions.get(key)
            if decision is None:
                unknown += 1
                continue
            used.add(key)
            if decision["verdict"] == "match":
                if claim["evidence"] == "unavailable":
                    raise ValueError("a match requires reviewed evidence")
                tid = decision["truth_id"]
                if tid not in truth:
                    raise ValueError("adjudication references unknown truth")
                if tid in matched:
                    fp += 1
                else:
                    matched.add(tid)
                    tp += 1
            elif decision["verdict"] == "false":
                fp += 1
            else:
                unknown += 1
        fn = len(truth - matched)
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        # No cross-setting aggregation: input identity differs by condition, while
        # the host must attest to equivalent source/task inputs independently.
        group = {k: meta[k] for k in ("model", "tools", "settings", "permissions", "revision")}
        results.append({"id": run["id"], "case_id": run["case_id"], "condition": run["condition"],
                        "repeat": run["repeat"], "status": run["status"], "reason": run["reason"],
                        "metadata": meta, "comparison_context": group, "checks": run["checks"],
                        "observations": run["observations"], "tp": tp, "fp": fp, "fn": fn,
                        "unknown": unknown, "precision": precision, "recall": recall})
        if run["status"] != "valid":
            for key in ("tp", "fp", "fn", "unknown", "precision", "recall"):
                results[-1][key] = None
    if used != set(decisions):
        raise ValueError("adjudication does not correspond to a supplied claim")
    groups = {}
    for item in results:
        context = json.dumps(item["comparison_context"], sort_keys=True, separators=(",", ":"))
        key = (item["case_id"], context, item["condition"])
        groups.setdefault(key, []).append(item)
    aggregates = []
    for (case_id, context, condition), items in sorted(groups.items()):
        valid = [item for item in items if item["status"] == "valid"]
        vals = [item["precision"] for item in valid if item["precision"] is not None]
        recalls = [item["recall"] for item in valid if item["recall"] is not None]
        tp = sum(x["tp"] for x in valid)
        fp = sum(x["fp"] for x in valid)
        fn = sum(x["fn"] for x in valid)
        aggregates.append({"case_id": case_id, "condition": condition, "comparison_context": json.loads(context),
                           "runs": len(items), "valid": len(valid), "invalid": sum(x["status"] == "invalid" for x in items),
                           "excluded": sum(x["status"] == "excluded" for x in items),
                           "tp": tp, "fp": fp, "fn": fn, "unknown": sum(x["unknown"] for x in valid),
                           "micro_precision": tp / (tp + fp) if tp + fp else None,
                           "micro_recall": tp / (tp + fn) if tp + fn else None,
                           "precision_n": len(vals), "recall_n": len(recalls),
                           "precision_range": [min(vals), max(vals)] if vals else None,
                           "recall_range": [min(recalls), max(recalls)] if recalls else None,
                           "precision_variance": statistics.variance(vals) if len(vals) > 1 else None,
                           "recall_variance": statistics.variance(recalls) if len(recalls) > 1 else None})
    missing = [{"case_id": case, "condition": condition, "repeat": repeat} for case in sorted(cases)
               for condition in CONDITIONS for repeat in range(protocol["repeats"])
               if (case, condition, repeat) not in slots]
    return {"schema_version": 1, "protocol": protocol, "runs": sorted(results, key=lambda x: x["id"]),
            "aggregates": aggregates, "missing": missing,
            "limitations": ["Adjudications, test outcomes, provenance and context are caller-supplied, not authenticated.",
                            "Unscored claims receive no credit; unmatched truth remains a false negative.",
                            "Comparable metadata does not establish causality or prevent leakage."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    args = parser.parse_args()
    try:
        data = policy.GO.read_graph(args.input, object_pairs_hook=policy.reject_duplicate_keys)
        print(json.dumps(evaluate(data), sort_keys=True, indent=2, allow_nan=False))
        return 0
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
