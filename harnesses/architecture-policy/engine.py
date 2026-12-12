"""Evaluate versioned, project-owned policy against existing Go graph evidence."""

import argparse
from datetime import date
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("go_boundary", ROOT / "harnesses/go-architecture/check.py")
GO = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GO)
MAX_RULES = 100
MAX_EXCEPTIONS = 10000


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def exact_object(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f"invalid {label} fields")


def iso_date(value):
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    try:
        result = date.fromisoformat(value)
    except ValueError as error:
        raise ValueError("date must be YYYY-MM-DD") from error
    if result.isoformat() != value:
        raise ValueError("date must be YYYY-MM-DD")
    return result


def text(value, label, limit=512):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"invalid {label}")
    return value


def validate_policy(policy):
    exact_object(policy, ("schema_version", "rules", "exceptions"), "policy")
    if type(policy["schema_version"]) is not int or policy["schema_version"] != 1:
        raise ValueError("unsupported policy schema")
    rules, exceptions = policy["rules"], policy["exceptions"]
    if not isinstance(rules, list) or not 1 <= len(rules) <= MAX_RULES:
        raise ValueError("invalid rule count")
    if not isinstance(exceptions, list) or len(exceptions) > MAX_EXCEPTIONS:
        raise ValueError("invalid exception count")
    by_id, configurations = {}, set()
    for rule in rules:
        exact_object(rule, ("id", "kind", "language", "source", "forbidden"), "rule")
        rid = text(rule["id"], "rule ID", 64)
        if not GO.RULE_ID.fullmatch(rid) or rid in by_id:
            raise ValueError("invalid or duplicate rule ID")
        if rule["kind"] != "go-import-boundary" or rule["language"] != "go":
            raise ValueError("unsupported rule kind or language")
        for prefix in (rule["source"], rule["forbidden"]):
            if not isinstance(prefix, str) or len(prefix) > 1024 or not GO.PREFIX.fullmatch(prefix) or ".." in prefix:
                raise ValueError("invalid package scope")
        key = (rule["source"], rule["forbidden"])
        if key[0] == key[1] or key in configurations:
            raise ValueError("ambiguous or duplicate rule scope")
        configurations.add(key)
        by_id[rid] = rule
    seen_ids, seen_findings = set(), set()
    for exception in exceptions:
        exact_object(exception, ("id", "rule_id", "source", "target", "rationale", "owner", "approval", "expires"), "exception")
        eid = text(exception["id"], "exception ID", 64)
        rid = text(exception["rule_id"], "exception rule ID", 64)
        if not GO.RULE_ID.fullmatch(eid) or eid in seen_ids or rid not in by_id:
            raise ValueError("invalid exception ID or rule reference")
        source = text(exception["source"], "exception source", 1030)
        target = text(exception["target"], "exception target", 1030)
        rule = by_id[rid]
        for node in (source, target):
            if not node.startswith("go:") or not GO.PREFIX.fullmatch(node[3:]) or ".." in node:
                raise ValueError("exception identity must be an exact Go package")
        if not GO.in_scope(source, rule["source"]) or not GO.in_scope(target, rule["forbidden"]) or source == target:
            raise ValueError("exception outside rule scope")
        identity = (rid, source, target)
        if identity in seen_findings:
            raise ValueError("duplicate exception for finding")
        for field in ("rationale", "owner", "approval"):
            text(exception[field], field)
        iso_date(exception["expires"])
        seen_ids.add(eid)
        seen_findings.add(identity)
    return by_id


def evaluate(policy, graph, evaluation_date):
    by_id = validate_policy(policy)
    as_of = iso_date(evaluation_date)
    exceptions = {(x["rule_id"], x["source"], x["target"]): x for x in policy["exceptions"]}
    found = set()
    results = []
    for rid in sorted(by_id):
        rule = by_id[rid]
        try:
            outcome = GO.check(graph, rid, rule["source"], rule["forbidden"])
        except ValueError as error:
            results.append({"rule_id": rid, "status": "incomplete", "error": str(error), "findings": []})
            continue
        findings = []
        for item in outcome["violations"]:
            identity = (rid, item["source"], item["target"])
            found.add(identity)
            exception = exceptions.get(identity)
            applied = exception is not None and iso_date(exception["expires"]) >= as_of
            findings.append({"identity": {"rule_id": rid, "source": item["source"], "target": item["target"]},
                             "evidence": item["evidence"], "suppressed": applied,
                             "exception_id": exception["id"] if applied else None})
        status = "incomplete" if outcome["status"] == "incomplete" else (
            "violation" if any(not item["suppressed"] for item in findings) else "pass")
        results.append({"rule_id": rid, "status": status, "upstream_status": outcome["status"],
                        "findings": findings, "unresolved_in_source": outcome["unresolved_in_source"],
                        "out_of_scope_imports": outcome["out_of_scope_imports"],
                        "limitations": outcome["input_limitations"] + outcome["limitations"]})
    exception_report = []
    for identity, exception in sorted(exceptions.items()):
        status = "expired" if iso_date(exception["expires"]) < as_of else (
            "applied" if identity in found else "unmatched")
        exception_report.append({**exception, "status": status})
    overall = ("incomplete" if any(r["status"] == "incomplete" for r in results) else
               "violation" if any(r["status"] == "violation" for r in results) else "pass")
    canonical = json.dumps(graph, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    policy_canonical = json.dumps(policy, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return {"schema_version": 1, "evaluation_date": evaluation_date,
            "provenance": {"graph_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
                           "policy_sha256": hashlib.sha256(policy_canonical.encode("utf-8")).hexdigest(),
                           "graph_schema_version": graph.get("schema_version") if isinstance(graph, dict) else None},
            "decision": overall, "rules": results, "exceptions": exception_report,
            "limitations": ["Observed lexical graph evidence only. Exception labels do not prove authorization."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", required=True, type=Path)
    parser.add_argument("--graph", required=True, type=Path)
    parser.add_argument("--date", required=True, help="explicit evaluation date, YYYY-MM-DD")
    args = parser.parse_args()
    try:
        result = evaluate(GO.read_graph(args.policy, object_pairs_hook=reject_duplicate_keys),
                          GO.read_graph(args.graph, object_pairs_hook=reject_duplicate_keys), args.date)
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return {"pass": 0, "violation": 1, "incomplete": 2}[result["decision"]]


if __name__ == "__main__":
    sys.exit(main())
