"""Shared structural validator for the version-1 readiness report."""
from pathlib import PurePosixPath
import re

DIMENSIONS = ("discoverability", "modifiability", "verifiability", "context_efficiency", "guardrails")
SHA = re.compile(r"sha256:[0-9a-f]{64}")
FINDING_ID = re.compile(r"AR-[A-Za-z0-9][A-Za-z0-9_-]{0,63}")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 4096


def relative(value):
    if not nonempty(value) or "\\" in value or ":" in value:
        return False
    path = PurePosixPath(value)
    return not path.is_absolute() and ".." not in path.parts


def strings(value, *, require=False):
    return isinstance(value, list) and (bool(value) or not require) and all(nonempty(x) for x in value)


def validate(report):
    if not isinstance(report, dict) or type(report.get("schema_version")) is not int or report["schema_version"] != 1:
        raise ValueError("invalid report schema")
    scope = report.get("scope")
    if (not isinstance(scope, dict) or not relative(scope.get("root")) or not nonempty(scope.get("revision"))
            or not nonempty(scope.get("business_purpose")) or not nonempty(scope.get("workflow"))
            or not strings(scope.get("constraints"), require=True)):
        raise ValueError("invalid scope")
    status = scope.get("artifact_status")
    if status not in ("compatible_unverified", "missing", "incompatible"):
        raise ValueError("invalid artifact status")
    for key in ("graph_identity", "metrics_identity"):
        value = scope.get(key)
        if not isinstance(value, str) or (value != "unknown" and not SHA.fullmatch(value)):
            raise ValueError("invalid artifact identity")
        if status == "compatible_unverified" and value == "unknown":
            raise ValueError("compatible artifacts require identities")
    evidence = report.get("evidence")
    if not isinstance(evidence, list) or len(evidence) > 1000:
        raise ValueError("invalid evidence list")
    ids = set()
    for item in evidence:
        if (not isinstance(item, dict) or not nonempty(item.get("id")) or item["id"] in ids
                or not relative(item.get("path")) or not nonempty(item.get("artifact"))
                or not nonempty(item.get("scope")) or not nonempty(item.get("fact"))):
            raise ValueError("invalid evidence record")
        ids.add(item["id"])
    dimensions = report.get("dimensions")
    if not isinstance(dimensions, dict) or set(dimensions) != set(DIMENSIONS):
        raise ValueError("all five dimensions are required")
    for item in dimensions.values():
        if (not isinstance(item, dict) or not nonempty(item.get("observation"))
                or not nonempty(item.get("interpretation"))
                or not strings(item.get("counterevidence")) or not strings(item.get("unknowns"), require=True)
                or item.get("confidence") not in ("low", "medium", "high")
                or item.get("agent_performance") != "unknown"
                or not strings(item.get("evidence_ids")) or not set(item["evidence_ids"]) <= ids):
            raise ValueError("invalid dimension")
    findings = report.get("findings")
    if not isinstance(findings, list) or len(findings) > 1000:
        raise ValueError("invalid findings")
    seen = set()
    for item in findings:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not FINDING_ID.fullmatch(item["id"]) or item["id"] in seen:
            raise ValueError("invalid or duplicate finding ID")
        seen.add(item["id"])
        if (item.get("dimension") not in DIMENSIONS
                or item.get("classification") not in ("observed", "hypothesis", "unknown")
                or not strings(item.get("evidence_ids")) or not set(item["evidence_ids"]) <= ids
                or (item["classification"] == "observed" and not item["evidence_ids"])
                or not all(nonempty(item.get(k)) for k in ("candidate", "workflow", "business_constraint", "verification"))
                or item.get("effort") not in ("low", "medium", "high", "unknown")
                or item.get("risk") not in ("low", "medium", "high", "unknown")):
            raise ValueError("invalid finding")
    if not strings(report.get("strengths")) or not strings(report.get("limitations"), require=True):
        raise ValueError("strengths and limitations required")
    alternatives = report.get("alternatives")
    if not isinstance(alternatives, dict) or not nonempty(alternatives.get("keep")) or not nonempty(alternatives.get("defer")):
        raise ValueError("keep and defer alternatives required")
    if report.get("disposition") not in ("investigate", "keep", "defer") or report.get("boundary_status") not in ("observed", "unconfirmed", "none"):
        raise ValueError("invalid disposition")
