"""Validate the portable design artifact; do not execute or modify a target."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("policy_reader", ROOT / "harnesses/architecture-policy/engine.py")
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
LIMIT = 200


def obj(value, fields, label):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError("invalid " + label + " fields")


def text(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 4096:
        raise ValueError("missing or invalid " + label)
    return value


def items(value, label, required=True):
    if not isinstance(value, list) or len(value) > LIMIT or (required and not value):
        raise ValueError("missing or invalid " + label)
    return value


def texts(value, label, required=True):
    for item in items(value, label, required):
        text(item, label)


def ident(value, label):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("invalid " + label)
    return value


def records(value, fields, label, required=True):
    result = {}
    for record in items(value, label, required):
        obj(record, fields, label)
        name = ident(record["id"], label + " ID")
        if name in result:
            raise ValueError("duplicate " + label + " ID")
        result[name] = record
    return result


def refs(value, known, label, required=True):
    array = items(value, label, required)
    if any(not isinstance(x, str) or x not in known for x in array) or len(set(array)) != len(array):
        raise ValueError("invalid " + label + " references")


def validate(design):
    obj(design, ("schema_version", "scenario", "scope", "business_objectives", "requirements",
                 "invariants", "constraints", "workload_assumptions", "unknowns", "comparison", "evidence",
                 "characteristics", "alternatives", "components", "dependencies", "contracts",
                 "decisions", "claims", "risks", "verification", "approval"), "design")
    if type(design["schema_version"]) is not int or design["schema_version"] != 1:
        raise ValueError("unsupported design schema")
    ident(design["scenario"], "scenario")
    scope = design["scope"]
    obj(scope, ("revision", "languages", "context"), "scope")
    text(scope["revision"], "revision")
    text(scope["context"], "scope context")
    languages = items(scope["languages"], "languages")
    if any(x not in ("java", "go") for x in languages) or len(set(languages)) != len(languages):
        raise ValueError("invalid languages")
    for key in ("business_objectives", "invariants", "workload_assumptions"):
        texts(design[key], key)
    texts(design["unknowns"], "unknowns", required=False)
    obj(design["comparison"], ("meaningful", "rationale"), "comparison")
    if type(design["comparison"]["meaningful"]) is not bool:
        raise ValueError("invalid comparison setting")
    text(design["comparison"]["rationale"], "comparison rationale")
    evidence = records(design["evidence"], ("id", "path", "fact"), "evidence", required=False)
    for record in evidence.values():
        path = text(record["path"], "evidence path")
        if path.startswith("/") or "\\" in path or ":" in path or ".." in path.split("/"):
            raise ValueError("evidence path must be relative")
        text(record["fact"], "evidence fact")
    requirements = records(design["requirements"], ("id", "statement", "evidence_ids"), "requirement")
    constraints = records(design["constraints"], ("id", "statement", "evidence_ids"), "constraint")
    for record in list(requirements.values()) + list(constraints.values()):
        text(record["statement"], "statement")
        refs(record["evidence_ids"], evidence, "evidence", required=False)
        if not record["evidence_ids"] and not design["unknowns"]:
            raise ValueError("unreferenced inputs require an explicit unknown")
    characteristics = records(design["characteristics"], ("id", "name", "priority", "rationale",
                              "conflicts", "acceptance", "feasibility", "requirement_ids"), "characteristic")
    for record in characteristics.values():
        for key in ("name", "rationale", "acceptance", "feasibility"):
            text(record[key], key)
        if record["priority"] not in ("high", "medium", "low"):
            raise ValueError("invalid characteristic priority")
        texts(record["conflicts"], "characteristic conflicts")
        refs(record["requirement_ids"], requirements, "requirements")
    alternatives = records(design["alternatives"], ("id", "name", "tradeoffs", "decision"), "alternative")
    if ((design["comparison"]["meaningful"] and len(alternatives) < 2)
            or sum(x["decision"] == "selected" for x in alternatives.values()) != 1):
        raise ValueError("provide meaningful alternatives and one selection")
    for record in alternatives.values():
        text(record["name"], "alternative name")
        text(record["tradeoffs"], "alternative tradeoffs")
        if record["decision"] not in ("selected", "deferred", "rejected"):
            raise ValueError("invalid alternative decision")
    components = records(design["components"], ("id", "module", "responsibility", "data_ownership", "requirement_ids"), "component")
    for record in components.values():
        text(record["module"], "component module")
        text(record["responsibility"], "component responsibility")
        text(record["data_ownership"], "data ownership")
        refs(record["requirement_ids"], requirements, "requirements")
    dependency_pairs = set()
    for dep in items(design["dependencies"], "dependencies", required=False):
        obj(dep, ("source", "target", "policy", "rationale"), "dependency")
        if dep["source"] not in components or dep["target"] not in components or dep["source"] == dep["target"]:
            raise ValueError("invalid dependency components")
        if dep["policy"] not in ("allowed", "forbidden"):
            raise ValueError("invalid dependency policy")
        pair = (dep["source"], dep["target"])
        if pair in dependency_pairs:
            raise ValueError("duplicate or contradictory dependency policy")
        dependency_pairs.add(pair)
        text(dep["rationale"], "dependency rationale")
    contracts = records(design["contracts"], ("id", "statement", "component_ids", "requirement_ids"), "contract")
    for record in contracts.values():
        text(record["statement"], "contract statement")
        refs(record["component_ids"], components, "components")
        refs(record["requirement_ids"], requirements, "requirements")
    decisions = records(design["decisions"], ("id", "status", "alternatives", "requirement_ids", "rationale", "keep_defer"), "decision")
    for record in decisions.values():
        if record["status"] != "proposed":
            raise ValueError("design decisions must be proposed")
        refs(record["alternatives"], alternatives, "alternatives")
        if design["comparison"]["meaningful"] and len(record["alternatives"]) < 2:
            raise ValueError("decision must compare alternatives")
        if not any(alternatives[a]["decision"] == "selected" for a in record["alternatives"]):
            raise ValueError("decision must reference the selected alternative")
        refs(record["requirement_ids"], requirements, "requirements")
        text(record["rationale"], "decision rationale")
        text(record["keep_defer"], "keep/defer")
    for claim in items(design["claims"], "claims"):
        obj(claim, ("statement", "kind", "evidence_ids"), "claim")
        text(claim["statement"], "claim")
        if claim["kind"] not in ("observed", "hypothesis", "unknown"):
            raise ValueError("invalid claim kind")
        refs(claim["evidence_ids"], evidence, "claim evidence", required=claim["kind"] == "observed")
    risks = records(design["risks"], ("id", "statement", "mitigation"), "risk")
    for record in risks.values():
        text(record["statement"], "risk statement")
        text(record["mitigation"], "risk mitigation")
    verification = records(design["verification"], ("id", "kind", "method", "prerequisites"), "verification")
    if {v["kind"] for v in verification.values()} != {"functional", "architecture"}:
        raise ValueError("functional and architecture verification are required")
    for record in verification.values():
        text(record["method"], "verification method")
        text(record["prerequisites"], "verification prerequisites")
    approval = design["approval"]
    obj(approval, ("status", "reference"), "approval")
    if approval["status"] not in ("proposed", "approved"):
        raise ValueError("invalid approval status")
    text(approval["reference"], "approval reference")
    return {"schema_version": 1, "valid": True, "scenario": design["scenario"], "approval": approval,
            "limitations": ["Structural validation does not authenticate evidence, requirements or approval."]}


def read(path):
    return reader.GO.read_graph(path, object_pairs_hook=reader.reject_duplicate_keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design", type=Path)
    args = parser.parse_args()
    try:
        result = validate(read(args.design))
        print(json.dumps(result, ensure_ascii=True, indent=2))
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
