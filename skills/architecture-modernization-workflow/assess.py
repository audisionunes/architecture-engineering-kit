"""Compose supplied evidence into a read-only modernization handoff."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import sys

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


verifier = load("modularity_verifier", "skills/modularity-analysis/verify_evidence.py")
roi = load("improvement_roi", "skills/architecture-improvement-roi/prioritize.py")
design_validator = load("design_contract", "skills/architecture-design-workflow/validate_design.py")


def obj(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError("invalid " + label + " fields")


def text(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 4096:
        raise ValueError("missing or invalid " + label)
    return value


def texts(value, label, required=True):
    if not isinstance(value, list) or len(value) > 200 or (required and not value):
        raise ValueError("missing or invalid " + label)
    for item in value:
        text(item, label)


def identity(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def relative(path):
    text(path, "scope root")
    if "\\" in path or ":" in path or PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts:
        raise ValueError("scope root must be relative")


def assess(data):
    obj(data, ("schema_version", "scope", "business", "graph", "metrics", "prioritization",
               "target_design", "alternatives", "risks", "decisions", "plan", "approval"), "assessment")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("unsupported assessment schema")
    scope = data["scope"]
    obj(scope, ("root", "revision", "language", "graph_scope", "metrics_scope"), "scope")
    relative(scope["root"])
    text(scope["revision"], "revision")
    if scope["revision"] == "unknown" or scope["language"] not in ("java", "go"):
        raise ValueError("known revision and supported language are required")
    if scope["graph_scope"] != scope["root"] or scope["metrics_scope"] != scope["root"]:
        raise ValueError("incompatible scope records")
    business = data["business"]
    obj(business, ("objectives", "requirements", "invariants", "constraints", "existing_tests", "unknowns"), "business")
    for key in ("objectives", "invariants", "constraints", "existing_tests"):
        texts(business[key], key)
    texts(business["unknowns"], "unknowns", required=False)
    if not isinstance(business["requirements"], list) or not 1 <= len(business["requirements"]) <= 200:
        raise ValueError("missing business requirements")
    requirement_ids = set()
    for requirement in business["requirements"]:
        obj(requirement, ("id", "statement"), "requirement")
        rid = text(requirement["id"], "requirement ID")
        text(requirement["statement"], "requirement statement")
        if rid in requirement_ids:
            raise ValueError("duplicate requirement ID")
        requirement_ids.add(rid)
    checks = verifier.verify(data["graph"], data["metrics"], scope["revision"], scope["graph_scope"], scope["metrics_scope"])
    if not checks["consistent"]:
        raise ValueError("incompatible graph and metrics evidence")
    if not data["graph"]["nodes"] or any(not node.startswith(scope["language"] + ":") for node in data["graph"]["nodes"]):
        raise ValueError("graph language does not match the declared single-language scope")
    graph_id, metrics_id = identity(data["graph"]), identity(data["metrics"])
    backlog = roi.prioritize(data["prioritization"])
    for entry in data["prioritization"].get("reports", []):
        report = entry["report"]
        report_scope = report["scope"]
        if report_scope["root"] != scope["root"] or report_scope["revision"] != scope["revision"]:
            raise ValueError("readiness scope or revision mismatch")
        if set(report_scope["constraints"]) != set(business["constraints"]):
            raise ValueError("readiness and modernization business constraints mismatch")
        if report_scope["artifact_status"] == "compatible_unverified" and (
                report_scope["graph_identity"] != graph_id or report_scope["metrics_identity"] != metrics_id):
            raise ValueError("readiness artifact identity mismatch")
    candidates = {c["id"]: c for group in backlog["groups"] for c in group["candidates"]}

    target = data["target_design"]
    obj(target, ("kind", "artifact", "applicability"), "target design")
    if target["kind"] == "none":
        if target["artifact"] is not None or target["applicability"] is not None:
            raise ValueError("missing target design must remain unknown")
        target_status = "not_supplied"
    else:
        obj(target["applicability"], ("status", "scope_fit", "business_fit", "tradeoffs"), "target applicability")
        if target["applicability"]["status"] not in ("applicable", "unknown", "incompatible"):
            raise ValueError("invalid target applicability")
        if target["applicability"]["status"] == "incompatible":
            raise ValueError("target design is marked incompatible")
        text(target["applicability"]["scope_fit"], "scope fit")
        text(target["applicability"]["business_fit"], "business fit")
        texts(target["applicability"]["tradeoffs"], "design tradeoffs")
        if target["kind"] == "aek-031":
            design_validator.validate(target["artifact"])
            languages = target["artifact"]["scope"]["languages"]
            target_requirements = {r["id"]: r["statement"] for r in target["artifact"]["requirements"]}
            target_constraints = {c["statement"] for c in target["artifact"]["constraints"]}
        elif target["kind"] == "equivalent":
            obj(target["artifact"], ("languages", "requirements", "constraints", "summary", "tradeoffs"), "equivalent design")
            texts(target["artifact"]["languages"], "equivalent languages")
            if not isinstance(target["artifact"]["requirements"], list):
                raise ValueError("invalid equivalent requirements")
            target_requirements = {}
            for requirement in target["artifact"]["requirements"]:
                obj(requirement, ("id", "statement"), "equivalent requirement")
                rid = text(requirement["id"], "equivalent requirement ID")
                if rid in target_requirements:
                    raise ValueError("duplicate equivalent requirement")
                target_requirements[rid] = text(requirement["statement"], "equivalent requirement")
            texts(target["artifact"]["constraints"], "equivalent constraints")
            target_constraints = set(target["artifact"]["constraints"])
            text(target["artifact"]["summary"], "equivalent summary")
            texts(target["artifact"]["tradeoffs"], "equivalent tradeoffs")
            languages = target["artifact"]["languages"]
        else:
            raise ValueError("unsupported target design kind")
        if (scope["language"] not in languages
                or any(target_requirements.get(r["id"]) != r["statement"] for r in business["requirements"])
                or set(business["constraints"]) != target_constraints):
            raise ValueError("target design scope, requirements or constraints do not match")
        target_status = "caller_assessed" if target["applicability"]["status"] == "applicable" else "unverified"

    alternatives = data["alternatives"]
    obj(alternatives, ("meaningful", "rationale", "options"), "alternatives")
    if type(alternatives["meaningful"]) is not bool:
        raise ValueError("invalid alternatives setting")
    text(alternatives["rationale"], "alternatives rationale")
    options = alternatives["options"]
    if not isinstance(options, list) or not 1 <= len(options) <= 200:
        raise ValueError("missing alternatives")
    kinds = set()
    for option in options:
        obj(option, ("kind", "description", "tradeoffs"), "alternative")
        if option["kind"] not in ("keep", "local", "larger") or option["kind"] in kinds:
            raise ValueError("invalid or duplicate alternative")
        kinds.add(option["kind"])
        text(option["description"], "alternative description")
        text(option["tradeoffs"], "alternative tradeoffs")
    if alternatives["meaningful"] and kinds != {"keep", "local", "larger"}:
        raise ValueError("meaningful comparison requires keep, local and larger options")
    report_map = {entry["id"]: entry["report"] for entry in data["prioritization"]["reports"]}
    for key in ("risks", "decisions"):
        if not isinstance(data[key], list) or len(data[key]) > 200:
            raise ValueError("invalid " + key)
    if (not data["risks"] or not data["decisions"]) and not business["unknowns"]:
        raise ValueError("missing risk or decision review requires explicit unknowns")

    def review_refs(report_id, ids, required):
        if report_id not in report_map or not isinstance(ids, list) or len(ids) > 200:
            raise ValueError("invalid review evidence")
        available = {item["id"] for item in report_map[report_id]["evidence"]}
        if any(not isinstance(item, str) or item not in available for item in ids) or len(set(ids)) != len(ids) or (required and not ids):
            raise ValueError("invalid review evidence")

    risk_ids = set()
    for risk in data["risks"]:
        obj(risk, ("id", "classification", "statement", "mitigation", "report_id", "evidence_ids"), "risk")
        rid = text(risk["id"], "risk ID")
        if rid in risk_ids or risk["classification"] not in ("observed", "hypothesis", "unknown"):
            raise ValueError("invalid or duplicate risk")
        risk_ids.add(rid)
        text(risk["statement"], "risk statement")
        text(risk["mitigation"], "risk mitigation")
        review_refs(risk["report_id"], risk["evidence_ids"], risk["classification"] == "observed")
    decision_ids = set()
    for decision in data["decisions"]:
        obj(decision, ("id", "status", "option", "rationale", "report_id", "evidence_ids"), "decision")
        did = text(decision["id"], "decision ID")
        if did in decision_ids or decision["status"] != "proposed" or decision["option"] not in kinds:
            raise ValueError("invalid or duplicate decision")
        decision_ids.add(did)
        text(decision["rationale"], "decision rationale")
        review_refs(decision["report_id"], decision["evidence_ids"], True)
    approval = data["approval"]
    obj(approval, ("plan", "execution"), "approval")
    for key in ("plan", "execution"):
        obj(approval[key], ("status", "reference"), key + " approval")
        if approval[key]["status"] not in ("proposed", "approved"):
            raise ValueError("invalid approval status")
        text(approval[key]["reference"], "approval reference")
    plan = data["plan"]
    if not isinstance(plan, list) or len(plan) > 200:
        raise ValueError("invalid plan")
    seen = set()
    for step in plan:
        obj(step, ("id", "candidate_id", "finding_id", "prerequisites", "functional_acceptance",
                   "architecture_check", "expected_metric_direction", "rollback", "stop_conditions"), "plan step")
        sid = text(step["id"], "step ID")
        if sid in seen or step["candidate_id"] not in candidates:
            raise ValueError("duplicate step or unknown candidate")
        seen.add(sid)
        if step["finding_id"] != candidates[step["candidate_id"]]["finding_id"]:
            raise ValueError("plan finding does not match candidate")
        for key in ("prerequisites", "functional_acceptance", "architecture_check", "rollback", "stop_conditions"):
            text(step[key], key)
        if step["expected_metric_direction"] not in ("non_increasing", "non_decreasing", "unchanged", "unknown"):
            raise ValueError("invalid expected metric direction")
    if approval["execution"]["status"] == "approved" and (
            approval["plan"]["status"] != "approved" or not plan or target_status != "caller_assessed"
            or any(candidates[s["candidate_id"]]["state"] != "ready" for s in plan)):
        raise ValueError("execution approval requires an approved plan, applicable target and ready candidates")
    return {"schema_version": 1, "mode": "planning_only", "scope": scope, "business": business,
            "evidence": {"graph_identity": graph_id, "metrics_identity": metrics_id, "consistency": checks},
            "readiness_status": "supplied" if data["prioritization"]["reports"] else "not_supplied",
            "readiness": [entry["report"] for entry in data["prioritization"]["reports"]],
            "backlog": backlog, "target_design": target, "target_status": target_status,
            "remaining_debt": [{"candidate_id": c["id"], "finding_id": c["finding_id"], "state": c["state"]}
                               for group in backlog["groups"] for c in group["candidates"]
                               if c["source"]["finding_classification"] == "observed"],
            "alternatives": alternatives, "risks": data["risks"], "decisions": data["decisions"],
            "plan": plan, "approval": approval,
            "actual_results": {"functional": "not_run", "architecture": "not_run", "behavior": "not_verified"},
            "limitations": ["Caller assertions, source identity and approvals are not authenticated.",
                            "Runtime evidence and model effectiveness were not measured."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    args = parser.parse_args()
    try:
        data = roi.reader.GO.read_graph(args.input, object_pairs_hook=roi.reader.reject_duplicate_keys)
        report = assess(data)
        output = json.dumps(report, ensure_ascii=True, indent=2, sort_keys=True, allow_nan=False)
        if len(output) > 16 * 1024 * 1024:
            raise ValueError("report exceeds size limit")
        print(output)
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
