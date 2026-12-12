"""Compare explicitly captured architecture evidence; never execute target code."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("policy_engine", ROOT / "harnesses/architecture-policy/engine.py")
policy_engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy_engine)
MAX_ITEMS = 10000
SHA = re.compile(r"^[0-9a-f]{64}$")
GRAPH_SCOPE = "go-production-java-all-lexical-v1"


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def exact(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError("invalid " + label + " fields")


def string(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 1024:
        raise ValueError("invalid " + label)
    return value


def version(value, label, expected=1):
    if type(value) is not int or value != expected:
        raise ValueError("unsupported " + label + " schema")


def identity(value):
    exact(value, ("rule_id", "source", "target"), "finding identity")
    return tuple(string(value[k], k) for k in ("rule_id", "source", "target"))


def validate_snapshot(snapshot):
    exact(snapshot, ("schema_version", "snapshot", "scope", "tools", "policy", "policy_result", "metrics", "java"), "snapshot")
    version(snapshot["schema_version"], "snapshot")
    string(snapshot["snapshot"], "snapshot identifier")
    string(snapshot["scope"], "scope")
    tools = snapshot["tools"]
    exact(tools, ("analyzer", "metrics", "policy", "java"), "tool versions")
    for key, value in tools.items():
        string(value, key + " version")
    rules = policy_engine.validate_policy(snapshot["policy"])
    result, metrics = snapshot["policy_result"], snapshot["metrics"]
    if not isinstance(result, dict) or not isinstance(metrics, dict):
        raise ValueError("missing upstream evidence")
    version(result.get("schema_version"), "policy result")
    version(metrics.get("schema_version"), "metrics", 2)
    if result.get("decision") not in ("pass", "violation", "incomplete"):
        raise ValueError("invalid policy decision")
    policy_engine.iso_date(result.get("evaluation_date"))
    prov, mprov = result.get("provenance"), metrics.get("provenance")
    if not isinstance(prov, dict) or not isinstance(mprov, dict):
        raise ValueError("missing provenance")
    if (prov.get("policy_sha256") != digest(snapshot["policy"])
            or not isinstance(prov.get("graph_sha256"), str)
            or not SHA.fullmatch(prov["graph_sha256"])
            or prov["graph_sha256"] != mprov.get("graph_sha256")
            or type(prov.get("graph_schema_version")) is not int or prov["graph_schema_version"] != 2
            or type(mprov.get("graph_schema_version")) is not int or mprov["graph_schema_version"] != 2
            or mprov.get("scope") != GRAPH_SCOPE
            or mprov.get("snapshot") != snapshot["snapshot"]
            or metrics.get("measurement") != "observed_internal_package_imports"):
        raise ValueError("inconsistent upstream provenance or measurement")
    results = result.get("rules")
    if not isinstance(results, list) or len(results) != len(rules):
        raise ValueError("invalid policy rule results")
    findings, seen_rules = {}, set()
    for rule in results:
        if not isinstance(rule, dict) or rule.get("rule_id") not in rules or rule["rule_id"] in seen_rules:
            raise ValueError("invalid or duplicate policy rule result")
        seen_rules.add(rule["rule_id"])
        if rule.get("status") not in ("pass", "violation", "incomplete") or not isinstance(rule.get("findings"), list):
            raise ValueError("invalid policy rule status")
        if "error" not in rule:
            if (rule.get("upstream_status") not in ("pass", "violation", "incomplete")
                    or not isinstance(rule.get("unresolved_in_source"), list)
                    or not isinstance(rule.get("limitations"), list)):
                raise ValueError("invalid upstream rule evidence")
            if (bool(rule["unresolved_in_source"]) != (rule["upstream_status"] == "incomplete")
                    or (rule["upstream_status"] == "pass" and rule["findings"])
                    or (rule["upstream_status"] == "violation" and not rule["findings"])):
                raise ValueError("inconsistent upstream rule evidence")
        elif rule["status"] != "incomplete" or rule["findings"]:
            raise ValueError("invalid upstream rule error")
        calculated = ("incomplete" if rule.get("upstream_status") == "incomplete" or "error" in rule else
                      "violation" if any(not x.get("suppressed") for x in rule["findings"] if isinstance(x, dict)) else "pass")
        if rule["status"] != calculated:
            raise ValueError("inconsistent policy rule status")
        for item in rule["findings"]:
            if not isinstance(item, dict):
                raise ValueError("invalid finding")
            key = identity(item.get("identity"))
            evidence = item.get("evidence")
            if (key[0] != rule["rule_id"] or key in findings or not isinstance(evidence, list)
                    or not evidence or len(evidence) > MAX_ITEMS
                    or any(not isinstance(x, str) or not x for x in evidence)
                    or len(set(evidence)) != len(evidence)
                    or type(item.get("suppressed")) is not bool
                    or not policy_engine.GO.in_scope(key[1], rules[key[0]]["source"])
                    or not policy_engine.GO.in_scope(key[2], rules[key[0]]["forbidden"])):
                raise ValueError("invalid or duplicate finding")
            findings[key] = item
    calculated = ("incomplete" if any(r["status"] == "incomplete" for r in results) else
                  "violation" if any(r["status"] == "violation" for r in results) else "pass")
    if result["decision"] != calculated:
        raise ValueError("inconsistent policy decision")
    if len(findings) > MAX_ITEMS:
        raise ValueError("too many findings")
    exceptions = result.get("exceptions")
    if not isinstance(exceptions, list) or len(exceptions) != len(snapshot["policy"]["exceptions"]):
        raise ValueError("invalid upstream exceptions")
    upstream = {e["id"]: e for e in snapshot["policy"]["exceptions"]}
    for e in exceptions:
        if not isinstance(e, dict) or e.get("id") not in upstream or e.get("status") not in ("applied", "expired", "unmatched"):
            raise ValueError("invalid upstream exception result")
        original = upstream.pop(e["id"])
        if {k: v for k, v in e.items() if k != "status"} != original:
            raise ValueError("upstream exception differs from policy")
        key = (e["rule_id"], e["source"], e["target"])
        expected = ("expired" if e["expires"] < result["evaluation_date"] else
                    "applied" if key in findings else "unmatched")
        if e["status"] != expected:
            raise ValueError("inconsistent upstream exception status")
    active = {(e["rule_id"], e["source"], e["target"]): e for e in exceptions if e["status"] == "applied"}
    for key, finding in findings.items():
        expected = active.get(key)
        if finding["suppressed"] != bool(expected) or finding.get("exception_id") != (expected["id"] if expected else None):
            raise ValueError("inconsistent finding suppression")
    packages = metrics.get("packages")
    if type(mprov.get("unresolved_import_count")) is not int or mprov["unresolved_import_count"] < 0:
        raise ValueError("invalid unresolved import count")
    if (type(mprov.get("uncertain_import_count")) is not int
            or not 0 <= mprov["uncertain_import_count"] <= mprov["unresolved_import_count"]):
        raise ValueError("invalid uncertain import count")
    if not isinstance(snapshot["java"], dict):
        raise ValueError("invalid Java evidence")
    if not isinstance(packages, list) or len(packages) > MAX_ITEMS:
        raise ValueError("invalid metrics packages")
    values = {}
    for package in packages:
        if not isinstance(package, dict):
            raise ValueError("invalid metrics package")
        name = string(package.get("package"), "package")
        if name in values:
            raise ValueError("duplicate metrics package")
        for metric in ("ca", "ce", "instability", "abstractness", "distance"):
            value = package.get(metric)
            if value is not None and (type(value) not in (int, float) or not math.isfinite(value) or value < 0):
                raise ValueError("invalid metric value")
            if metric not in package:
                raise ValueError("missing metric")
        values[name] = package
    return findings, values


def validate_config(config):
    exact(config, ("schema_version", "scope", "metrics", "exceptions", "java_checks"), "configuration")
    version(config["schema_version"], "configuration")
    string(config["scope"], "scope")
    for key in ("metrics", "exceptions", "java_checks"):
        if not isinstance(config[key], list) or len(config[key]) > MAX_ITEMS:
            raise ValueError("invalid " + key)
    seen = set()
    for item in config["metrics"]:
        exact(item, ("package", "metric", "direction"), "metric ratchet")
        key = (string(item["package"], "package"), item["metric"])
        if key in seen or item["metric"] not in ("ca", "ce", "instability", "abstractness", "distance") or item["direction"] not in ("non_increasing", "non_decreasing"):
            raise ValueError("invalid or duplicate metric ratchet")
        seen.add(key)
    seen = set()
    ids = set()
    for item in config["exceptions"]:
        exact(item, ("id", "identity", "max_evidence_files", "expires", "owner", "approval", "rationale"), "ratchet exception")
        key = identity(item["identity"])
        eid = string(item["id"], "exception id")
        if key in seen or eid in ids or type(item["max_evidence_files"]) is not int or not 1 <= item["max_evidence_files"] <= MAX_ITEMS:
            raise ValueError("invalid or duplicate ratchet exception")
        policy_engine.iso_date(item["expires"])
        for field in ("owner", "approval", "rationale"):
            string(item[field], field)
        seen.add(key)
        ids.add(eid)
    if len(set(config["java_checks"])) != len(config["java_checks"]):
        raise ValueError("duplicate Java check")
    for check in config["java_checks"]:
        string(check, "Java check")


def java_status(snapshot, check):
    value = snapshot["java"].get(check)
    if (not isinstance(value, dict) or set(value) != {"status", "snapshot", "scope", "sha256"}
            or value.get("snapshot") != snapshot["snapshot"] or value.get("scope") != snapshot["scope"]
            or not isinstance(value.get("sha256"), str) or not SHA.fullmatch(value["sha256"])
            or value.get("status") not in ("pass", "violation", "incomplete")):
        return "incomplete", value
    return value["status"], value


def capture_baseline(snapshot, config):
    validate_config(config)
    _, values = validate_snapshot(snapshot)
    if config["scope"] != snapshot["scope"]:
        raise ValueError("incompatible scope")
    if snapshot["policy_result"]["decision"] == "incomplete":
        raise ValueError("cannot capture an incomplete baseline")
    if config["metrics"] and snapshot["metrics"]["provenance"]["uncertain_import_count"]:
        raise ValueError("cannot capture baseline with uncertain metric evidence")
    for item in config["metrics"]:
        if values.get(item["package"], {}).get(item["metric"]) is None:
            raise ValueError("cannot capture baseline with unavailable required metric")
    for check in config["java_checks"]:
        if java_status(snapshot, check)[0] != "pass":
            raise ValueError("cannot capture baseline without passing required Java evidence")
    return {"schema_version": 1, "snapshot": snapshot, "snapshot_sha256": digest(snapshot),
            "ratchets_sha256": digest({k: v for k, v in config.items() if k != "exceptions"})}


def compare(baseline, current, config, as_of):
    exact(baseline, ("schema_version", "snapshot", "snapshot_sha256", "ratchets_sha256"), "baseline")
    version(baseline["schema_version"], "baseline")
    if baseline["snapshot_sha256"] != digest(baseline["snapshot"]):
        raise ValueError("baseline hash mismatch")
    validate_config(config)
    if baseline["ratchets_sha256"] != digest({k: v for k, v in config.items() if k != "exceptions"}):
        raise ValueError("changed ratchet configuration")
    policy_engine.iso_date(as_of)
    old = baseline["snapshot"]
    before, old_metrics = validate_snapshot(old)
    after, new_metrics = validate_snapshot(current)
    if old["scope"] != config["scope"] or current["scope"] != config["scope"]:
        raise ValueError("incompatible scope")
    if old["tools"] != current["tools"]:
        raise ValueError("incompatible tool versions")
    if digest(old["policy"]["rules"]) != digest(current["policy"]["rules"]):
        raise ValueError("changed policy semantics")
    if current["policy_result"]["evaluation_date"] != as_of:
        raise ValueError("policy evaluation date differs from trusted date")
    incomplete = old["policy_result"]["decision"] == "incomplete" or current["policy_result"]["decision"] == "incomplete"
    incomplete = incomplete or any(r["status"] == "incomplete" for s in (old, current) for r in s["policy_result"]["rules"])
    reasons = ["policy evidence incomplete"] if incomplete else []
    if config["metrics"] and any(s["metrics"]["provenance"]["uncertain_import_count"] for s in (old, current)):
        incomplete = True
        reasons.append("metric graph contains uncertain imports")
    changes = []
    exceptions = {identity(e["identity"]): e for e in config["exceptions"]}
    used = set()
    violation = False
    for key in sorted(set(before) | set(after)):
        prior, present = before.get(key), after.get(key)
        count_old = len(prior["evidence"]) if prior else 0
        count_new = len(present["evidence"]) if present else 0
        category = ("new" if not prior else "resolved" if not present else
                    "worsened" if count_new > count_old else
                    "authorization_lost" if prior["suppressed"] and not present["suppressed"] else "tolerated")
        exception = exceptions.get(key)
        applied = bool(category in ("new", "worsened", "authorization_lost") and exception
                       and exception["expires"] >= as_of and count_new <= exception["max_evidence_files"])
        if applied:
            used.add(key)
        if category in ("new", "worsened", "authorization_lost") and not applied:
            violation = True
        changes.append({"identity": dict(zip(("rule_id", "source", "target"), key)), "status": category,
                        "baseline_evidence": prior["evidence"] if prior else [],
                        "current_evidence": present["evidence"] if present else [],
                        "baseline_finding": prior, "current_finding": present,
                        "exception_id": exception["id"] if applied else None})
    metrics_out = []
    for item in sorted(config["metrics"], key=lambda x: (x["package"], x["metric"])):
        package, metric = item["package"], item["metric"]
        a = old_metrics.get(package, {}).get(metric)
        b = new_metrics.get(package, {}).get(metric)
        if a is None or b is None:
            status = "incomplete"
            incomplete = True
            reasons.append("metric unavailable: " + package + " " + metric)
        else:
            worsened = b > a if item["direction"] == "non_increasing" else b < a
            status = "violation" if worsened else "pass"
            violation |= worsened
        metrics_out.append({**item, "baseline": a, "current": b, "status": status})
    java_out = []
    for check in sorted(config["java_checks"]):
        for snap, label in ((old, "baseline"), (current, "current")):
            status, value = java_status(snap, check)
            incomplete |= status == "incomplete"
            if status == "incomplete":
                reasons.append("Java evidence unavailable: " + label + " " + check)
            violation |= status == "violation"
            java_out.append({"check": check, "snapshot": label, "status": status, "evidence": value})
    decisions = []
    for key, exc in sorted(exceptions.items()):
        changed = key in after and (key not in before or len(after[key]["evidence"]) > len(before[key]["evidence"])
                                    or (before[key]["suppressed"] and not after[key]["suppressed"]))
        status = ("expired" if exc["expires"] < as_of else "applied" if key in used else
                  "insufficient_coverage" if changed else "unmatched")
        decisions.append({**exc, "status": status})
    status = "incomplete" if incomplete else "violation" if violation else "pass"
    return {"schema_version": 1, "decision": status, "evaluation_date": as_of,
            "provenance": {"baseline_snapshot": old["snapshot"], "current_snapshot": current["snapshot"],
                           "scope": config["scope"], "tools": current["tools"],
                           "baseline_sha256": baseline["snapshot_sha256"], "current_sha256": digest(current),
                           "configuration_sha256": digest(config),
                           "baseline_policy": old["policy_result"]["provenance"],
                           "current_policy": current["policy_result"]["provenance"],
                           "baseline_metrics": old["metrics"]["provenance"],
                           "current_metrics": current["metrics"]["provenance"]},
            "findings": changes, "metrics": metrics_out,
            "packages": {"new": sorted(set(new_metrics) - set(old_metrics)),
                         "removed": sorted(set(old_metrics) - set(new_metrics))},
            "java_checks": java_out, "ratchet_exceptions": decisions,
            "policy_exceptions": {"baseline": old["policy_result"]["exceptions"],
                                  "current": current["policy_result"]["exceptions"]},
            "policy_rules": {"baseline": old["policy_result"]["rules"],
                             "current": current["policy_result"]["rules"]},
            "incomplete_reasons": reasons,
            "limitations": ["Hashes identify evidence, not authenticity. Go findings are lexical package edges.",
                            "Java evidence is an external status, not finding-level policy evaluation."]}


def read(path):
    return policy_engine.GO.read_graph(path, object_pairs_hook=policy_engine.reject_duplicate_keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    capture = sub.add_parser("baseline")
    capture.add_argument("--snapshot", type=Path, required=True)
    capture.add_argument("--config", type=Path, required=True)
    evaluate = sub.add_parser("evaluate")
    evaluate.add_argument("--baseline", type=Path, required=True)
    evaluate.add_argument("--current", type=Path, required=True)
    evaluate.add_argument("--config", type=Path, required=True)
    evaluate.add_argument("--date", required=True)
    args = parser.parse_args()
    try:
        if args.command == "baseline":
            snapshot = read(args.snapshot)
            config = read(args.config)
            output = capture_baseline(snapshot, config)
            code = 0
        else:
            output = compare(read(args.baseline), read(args.current), read(args.config), args.date)
            code = {"pass": 0, "violation": 1, "incomplete": 2}[output["decision"]]
        print(json.dumps(output, ensure_ascii=True, indent=2, allow_nan=False))
        return code
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
