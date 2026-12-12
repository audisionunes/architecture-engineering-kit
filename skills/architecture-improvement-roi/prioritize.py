"""Order supplied improvement candidates; no repository inspection or modification."""
import argparse
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("readiness_contract", ROOT / "skills/agentic-readiness/evaluations/evaluate.py")
readiness = importlib.util.module_from_spec(spec)
spec.loader.exec_module(readiness)
spec = importlib.util.spec_from_file_location("policy_reader", ROOT / "harnesses/architecture-policy/engine.py")
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)
CONVENTION = "ordinal-low-medium-high-v1"
ORDINAL = {"low": 1, "medium": 2, "high": 3}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
MAX_ITEMS = 1000
MAX_OUTPUT_BYTES = 16 * 1024 * 1024


def exact(value, fields, label):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError("invalid " + label + " fields")


def text(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 4096:
        raise ValueError("invalid " + label)
    return value


def identifier(value, label):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("invalid " + label)
    return value


def list_of(value, label):
    if not isinstance(value, list) or len(value) > MAX_ITEMS:
        raise ValueError("invalid " + label)
    return value


def references(value, available, *, required):
    list_of(value, "evidence references")
    if (any(not isinstance(x, str) for x in value) or len(set(value)) != len(value)
            or not set(value) <= available or (required and not value)):
        raise ValueError("invalid evidence references")


def estimate(value, evidence_ids, label):
    exact(value, ("level", "rationale", "evidence_ids"), label)
    if value["level"] not in (*ORDINAL, "unknown"):
        raise ValueError("invalid " + label + " level")
    text(value["rationale"], label + " rationale")
    references(value["evidence_ids"], evidence_ids, required=value["level"] != "unknown")


def condition(value, evidence_ids, label):
    exact(value, ("status", "rationale", "evidence_ids"), label)
    if value["status"] not in ("clear", "blocked", "unknown"):
        raise ValueError("invalid " + label + " status")
    text(value["rationale"], label + " rationale")
    references(value["evidence_ids"], evidence_ids, required=value["status"] != "unknown")


def report_digest(report):
    data = json.dumps(report, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return "sha256:" + hashlib.sha256(data.encode("utf-8")).hexdigest()


def prioritize(data):
    exact(data, ("schema_version", "reports", "candidates"), "input")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("unsupported input schema")
    reports, report_hashes, report_findings, report_evidence = {}, {}, {}, {}
    for entry in list_of(data["reports"], "reports"):
        exact(entry, ("id", "repository", "task_scope", "convention", "provenance", "comparability", "report"), "report entry")
        rid = identifier(entry["id"], "report ID")
        if rid in reports:
            raise ValueError("duplicate report ID")
        for field in ("repository", "task_scope", "convention"):
            text(entry[field], field)
        exact(entry["provenance"], ("status", "reference"), "provenance")
        if entry["provenance"]["status"] not in ("confirmed_by_caller", "unverified", "unknown"):
            raise ValueError("invalid provenance status")
        text(entry["provenance"]["reference"], "provenance reference")
        exact(entry["comparability"], ("status", "rationale"), "comparability")
        if entry["comparability"]["status"] not in ("confirmed_by_caller", "unverified", "unknown"):
            raise ValueError("invalid comparability status")
        text(entry["comparability"]["rationale"], "comparability rationale")
        readiness.validate(entry["report"])
        if len(entry["report"]["scope"]["constraints"]) > MAX_ITEMS:
            raise ValueError("too many scope constraints")
        reports[rid] = entry
        report_hashes[rid] = report_digest(entry["report"])
        report_findings[rid] = {f["id"]: f for f in entry["report"]["findings"]}
        report_evidence[rid] = {e["id"] for e in entry["report"]["evidence"]}
    outputs, seen, output_size = [], set(), 0
    for item in list_of(data["candidates"], "candidates"):
        exact(item, ("id", "report_id", "finding_id", "estimates", "risk", "reversibility",
                     "dependencies", "constraints", "verification", "next_experiment", "keep", "defer"), "candidate")
        cid = identifier(item["id"], "candidate ID")
        if cid in seen:
            raise ValueError("duplicate candidate ID")
        seen.add(cid)
        report_id = identifier(item["report_id"], "report ID")
        if report_id not in reports:
            raise ValueError("unknown report ID")
        entry = reports[report_id]
        report = entry["report"]
        finding_id = item["finding_id"]
        if not isinstance(finding_id, str) or finding_id not in report_findings[report_id]:
            raise ValueError("unknown readiness finding ID")
        finding = report_findings[report_id][finding_id]
        evidence_ids = report_evidence[report_id]
        exact(item["estimates"], ("impact", "frequency", "confidence", "effort"), "estimates")
        for key, value in item["estimates"].items():
            estimate(value, evidence_ids, key)
        estimate(item["risk"], evidence_ids, "risk")
        exact(item["reversibility"], ("status", "rationale", "evidence_ids"), "reversibility")
        if item["reversibility"]["status"] not in ("reversible", "partial", "irreversible", "unknown"):
            raise ValueError("invalid reversibility")
        text(item["reversibility"]["rationale"], "reversibility rationale")
        references(item["reversibility"]["evidence_ids"], evidence_ids,
                   required=item["reversibility"]["status"] != "unknown")
        dependencies, dep_ids = list_of(item["dependencies"], "dependencies"), set()
        for dep in dependencies:
            exact(dep, ("id", "status", "rationale", "evidence_ids"), "dependency")
            dep_id = identifier(dep["id"], "dependency ID")
            if dep_id in dep_ids or dep["status"] not in ("satisfied", "pending", "unknown"):
                raise ValueError("invalid or duplicate dependency")
            dep_ids.add(dep_id)
            text(dep["rationale"], "dependency rationale")
            references(dep["evidence_ids"], evidence_ids, required=dep["status"] != "unknown")
        exact(item["constraints"], ("security", "business"), "constraints")
        for key, value in item["constraints"].items():
            condition(value, evidence_ids, key)
        for key in ("verification", "next_experiment", "keep", "defer"):
            text(item[key], key)

        blocked, unknown = [], []
        for key in ("security", "business"):
            state = item["constraints"][key]["status"]
            if state == "blocked":
                blocked.append(key + " constraint")
            elif state == "unknown":
                unknown.append(key + " constraint")
        blocked.extend("dependency " + d["id"] for d in dependencies if d["status"] == "pending")
        unknown.extend("dependency " + d["id"] for d in dependencies if d["status"] == "unknown")
        if entry["convention"] != CONVENTION:
            unknown.append("unsupported estimation convention")
        if report["scope"]["artifact_status"] != "compatible_unverified":
            unknown.append("readiness artifacts missing or incompatible")
        if report["scope"]["revision"] == "unknown" or entry["provenance"]["status"] != "confirmed_by_caller":
            unknown.append("source provenance not confirmed by caller")
        if not finding["evidence_ids"] or finding["classification"] == "unknown":
            unknown.append("finding evidence unavailable")
        unknown.extend(key + " estimate" for key in ("impact", "frequency", "confidence", "effort")
                       if item["estimates"][key]["level"] == "unknown")
        if item["risk"]["level"] == "unknown":
            unknown.append("risk estimate")
        if item["reversibility"]["status"] == "unknown":
            unknown.append("reversibility")
        if item["reversibility"]["status"] == "irreversible":
            blocked.append("irreversible change requires separate review")
        state = "blocked" if blocked else "deferred" if unknown else "ready"
        heuristic = None
        if state == "ready":
            values = [ORDINAL[item["estimates"][key]["level"]] for key in ("impact", "frequency", "confidence", "effort")]
            heuristic = Fraction(values[0] * values[1] * values[2], values[3])
        selected_ids = set(finding["evidence_ids"])
        for value in item["estimates"].values():
            selected_ids.update(value["evidence_ids"])
        for value in item["constraints"].values():
            selected_ids.update(value["evidence_ids"])
        selected_ids.update(item["risk"]["evidence_ids"])
        selected_ids.update(item["reversibility"]["evidence_ids"])
        for dependency in dependencies:
            selected_ids.update(dependency["evidence_ids"])
        scope = report["scope"]
        result = {**item, "state": state, "blocked_reasons": blocked, "unknowns": unknown,
                  "source": {"repository": entry["repository"], "report_id": report_id,
                             "report_sha256": report_hashes[report_id], "finding_id": finding["id"],
                             "finding_classification": finding["classification"], "finding": finding, "scope": scope,
                             "provenance": entry["provenance"], "comparability": entry["comparability"],
                             "limitations": report["limitations"]},
                  "supplied_evidence": [e for e in report["evidence"] if e["id"] in selected_ids],
                  "ordinal_heuristic": None, "rank": None}
        output_size += len(json.dumps(result, ensure_ascii=True, separators=(",", ":"), allow_nan=False))
        if output_size > MAX_OUTPUT_BYTES:
            raise ValueError("output exceeds size limit")
        partition = "shared" if entry["comparability"]["status"] == "confirmed_by_caller" else "report:" + report_id
        group = (entry["task_scope"], scope["workflow"], entry["convention"], scope["business_purpose"],
                 tuple(sorted(scope["constraints"])), partition)
        outputs.append((group, cid, heuristic, result))

    groups = []
    for group in sorted({x[0] for x in outputs}):
        members = [x for x in outputs if x[0] == group]
        ordered = sorted((x for x in members if x[2] is not None), key=lambda x: (-x[2], x[1]))
        rank, previous = 0, None
        for _, _, value, result in ordered:
            if value != previous:
                rank += 1
                previous = value
            result["rank"] = rank
            result["ordinal_heuristic"] = {"numerator": value.numerator, "denominator": value.denominator}
        rest = sorted((x for x in members if x[2] is None), key=lambda x: (x[3]["state"], x[1]))
        groups.append({"task_scope": group[0], "workflow": group[1], "convention": group[2],
                       "business_purpose": group[3], "constraints": list(group[4]), "partition": group[5],
                       "candidates": [x[3] for x in ordered + rest]})
    return {"schema_version": 1, "groups": groups, "no_candidates": not outputs, "financial_roi": "not calculated",
            "limitations": ["Ordinal heuristic is directional, not money or measured productivity.",
                            "Comparability, source authenticity and approvals are caller assertions.",
                            "Small changes in supported estimates may change ordering; inspect ties and alternatives."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    args = parser.parse_args()
    try:
        data = reader.GO.read_graph(args.input, object_pairs_hook=reader.reject_duplicate_keys)
        result = prioritize(data)
        output = json.dumps(result, ensure_ascii=True, indent=2, sort_keys=True, allow_nan=False)
        if len(output) > MAX_OUTPUT_BYTES:
            raise ValueError("output exceeds size limit")
        print(output)
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
