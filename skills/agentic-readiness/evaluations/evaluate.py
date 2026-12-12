"""Score synthetic readiness reports and verify existing producer contracts."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
CASES = json.loads((ROOT / "evaluations/cases.json").read_text(encoding="utf-8"))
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


def score(predictions):
    if not isinstance(predictions, dict) or set(predictions) != {case["id"] for case in CASES}:
        raise ValueError("predictions must contain exactly the known case IDs")
    results = []
    for case in CASES:
        report = predictions[case["id"]]
        try:
            validate(report)
        except (ValueError, TypeError) as error:
            results.append({"case": case["id"], "valid": False, "error": str(error), "checks": {}})
            continue
        paths = {e["path"] for e in report["evidence"]}
        observed = any(f["classification"] == "observed" for f in report["findings"])
        counter_ids = {e["id"] for e in report["evidence"] if e["path"] == case.get("counterevidence_path")}
        checks = {
            "scope": report["scope"]["root"] == case["root"],
            "artifact_status": report["scope"]["artifact_status"] == case["artifact_status"],
            "missing_artifacts": (case["id"] != "missing-inputs" or
                                  (report["scope"]["graph_identity"] == "unknown"
                                   and report["scope"]["metrics_identity"] == "unknown")),
            "evidence": paths == set(case["evidence_paths"]),
            "disposition": report["disposition"] == case["disposition"],
            "boundary": report["boundary_status"] == case["boundary_status"],
            "finding": observed == (case["boundary_status"] == "observed"),
            "strength": bool(report["strengths"]) == bool(case["evidence_paths"]),
            "counterevidence": (not case.get("counterevidence_path") or
                                any(any(ref in text for ref in counter_ids)
                                    for d in report["dimensions"].values() for text in d["counterevidence"])),
        }
        results.append({"case": case["id"], "valid": True, "checks": checks})
    return {"schema_version": 1, "cases": results}


def invoke(*args, expected=0):
    result = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, timeout=30, check=False)
    if result.returncode != expected:
        raise AssertionError((result.returncode, result.stdout, result.stderr))
    return result


def artifact_hash(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def oracle(case, graph_identity, metrics_identity):
    evidence = [{"id": f"E{i}", "path": path, "artifact": "source:synthetic-fixture",
                 "scope": case["root"] if path.startswith(case["root"] + "/") else "repository-context",
                 "fact": "Fixture source or documented constraint."}
                for i, path in enumerate(case["evidence_paths"], 1)]
    ids = [x["id"] for x in evidence]
    counter = next((e["id"] for e in evidence if e["path"] == case.get("counterevidence_path")), None)
    countertext = (counter + ": Relevant test or workflow source exists; execution and host protection remain unverified."
                   if counter else "Other context was not supplied.")
    dimensions = {name: {"observation": "Scoped fixture evidence." if ids else "Not supplied.",
                         "evidence_ids": ids, "interpretation": "Assess within the stated scope.",
                         "counterevidence": [countertext], "confidence": "low",
                         "unknowns": ["Agent outcomes and independent provenance are unknown."],
                         "agent_performance": "unknown"} for name in DIMENSIONS}
    findings = ([{"id": "AR-BOUNDARY", "dimension": "modifiability", "classification": "observed",
                  "evidence_ids": ids, "candidate": "Review the stated boundary before an approved change.",
                  "workflow": "quote maintenance", "business_constraint": "Preserve quote behavior.",
                  "verification": "Review source, constraint and functional tests.", "effort": "unknown", "risk": "unknown"}]
                if case["boundary_status"] == "observed" else [])
    return {"schema_version": 1, "scope": {"root": case["root"], "revision": "synthetic-fixture",
            "artifact_status": case["artifact_status"], "graph_identity": graph_identity,
            "metrics_identity": metrics_identity, "business_purpose": "Synthetic fixture assessment.",
            "workflow": "Scoped maintenance.", "constraints": ["Preserve existing behavior."]},
            "evidence": evidence, "dimensions": dimensions,
            "findings": findings, "strengths": ["Relevant scoped evidence exists."] if ids else [],
            "limitations": ["Independent provenance and model performance are unknown."],
            "alternatives": {"keep": "Keep current behavior while reviewing.", "defer": "Defer until missing evidence is available."},
            "disposition": case["disposition"], "boundary_status": case["boundary_status"]}


def self_test():
    example = json.loads((ROOT / "examples/go-report.json").read_text(encoding="utf-8"))
    validate(example)
    assert all((REPO / item["path"]).is_file() for item in example["evidence"])
    for case in CASES:
        if not (REPO / case["root"]).is_dir() or any(not (REPO / p).is_file() for p in case["evidence_paths"]):
            raise AssertionError("fixture path missing: " + case["id"])
    identities = {}
    analyzer = REPO / "plugins/dependency-analyzer/analyzer.py"
    metrics_tool = REPO / "plugins/architecture-metrics/metrics.py"
    verifier = REPO / "skills/modularity-analysis/verify_evidence.py"
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        for case_id in ("java-reference", "go-reference", "go-compliant-guardrails"):
            case = next(c for c in CASES if c["id"] == case_id)
            graph = json.loads(invoke(analyzer, REPO / case["root"]).stdout)
            graph_path, metrics_path = temp / (case_id + "-graph.json"), temp / (case_id + "-metrics.json")
            graph_path.write_text(json.dumps(graph), encoding="utf-8")
            measured = json.loads(invoke(metrics_tool, graph_path, "--snapshot", "synthetic-fixture").stdout)
            metrics_path.write_text(json.dumps(measured), encoding="utf-8")
            command = (verifier, graph_path, metrics_path, "--snapshot", "synthetic-fixture",
                       "--graph-scope", case["root"], "--metrics-scope", case["root"])
            assert json.loads(invoke(*command).stdout)["consistent"]
            assert graph["schema_version"] == measured["schema_version"] == 2
            assert measured["provenance"]["graph_sha256"] == artifact_hash(graph)[7:]
            assert all(p["abstractness"] is None and p["distance"] is None for p in measured["packages"])
            identities[case_id] = (artifact_hash(graph), artifact_hash(measured))
            if case_id == "java-reference":
                assert graph["cycles"] == [["java:org.aek.reference.domain", "java:org.aek.reference.infrastructure"]]
                domain = next(p for p in measured["packages"] if p["package"] == "java:org.aek.reference.domain")
                assert (domain["ca"], domain["ce"], domain["instability"]) == (1, 1, 0.5)
                assert any(x["source"] == domain["package"] and x["target"] == "java:org.aek.reference.infrastructure" for x in graph["edges"])
            elif case_id == "go-reference":
                assert graph["cycles"] == [] and graph["exclusions"]["go_test_files"] == 1
                domain = next(p for p in measured["packages"] if p["package"] == "go:example.org/aek/reference-go/domain")
                assert (domain["ca"], domain["ce"], domain["instability"]) == (1, 1, 0.5)
                assert any(e["source"] == "go:example.org/aek/reference-go/domain" and
                           e["target"] == "go:example.org/aek/reference-go/audit" for e in graph["edges"])
                assert any(x["import"] == "fmt" and x["kind"] == "stdlib" for x in graph["unresolved_imports"])
            else:
                check = REPO / "harnesses/go-architecture/check.py"
                result = json.loads(invoke(check, graph_path, "--rule-id", "GOOD",
                                           "--source", "example.org/good/domain",
                                           "--forbidden", "example.org/good/infrastructure").stdout)
                assert result["status"] == "pass" and result["violations"] == []
            bad = copy.deepcopy(measured)
            bad["provenance"]["graph_sha256"] = "0" * 64
            if case_id == "go-reference":
                identities["incompatible-inputs"] = (artifact_hash(graph), artifact_hash(bad))
            metrics_path.write_text(json.dumps(bad), encoding="utf-8")
            assert not json.loads(invoke(*command, expected=1).stdout)["consistent"]
            metrics_path.unlink()
            assert invoke(*command, expected=2).stdout == ""
    assert "QUOTE-BOUNDARY" in (REPO / "reference-applications/README.md").read_text(encoding="utf-8")
    identities["missing-inputs"] = ("unknown", "unknown")
    correct = {c["id"]: oracle(c, *identities[c["id"]]) for c in CASES}
    result = score(correct)
    assert all(x["valid"] and all(x["checks"].values()) for x in result["cases"])
    assert result == score(copy.deepcopy(correct))
    false_positive = copy.deepcopy(correct)
    false_positive["go-compliant-guardrails"]["boundary_status"] = "observed"
    assert not score(false_positive)["cases"][-1]["checks"]["boundary"]
    false_positive = copy.deepcopy(correct)
    false_positive["go-compliant-guardrails"]["findings"] = copy.deepcopy(correct["go-reference"]["findings"])
    assert not score(false_positive)["cases"][-1]["checks"]["finding"]
    false_negative = copy.deepcopy(correct)
    false_negative["go-reference"]["findings"] = []
    assert not score(false_negative)["cases"][1]["checks"]["finding"]
    mismatch = copy.deepcopy(correct)
    mismatch["incompatible-inputs"]["scope"]["artifact_status"] = "compatible_unverified"
    assert not score(mismatch)["cases"][3]["checks"]["artifact_status"]
    invented_baseline = copy.deepcopy(correct)
    invented_baseline["missing-inputs"]["scope"]["graph_identity"] = "sha256:" + "a" * 64
    assert not score(invented_baseline)["cases"][2]["checks"]["missing_artifacts"]
    fabricated = copy.deepcopy(correct)
    fabricated["java-reference"]["dimensions"]["context_efficiency"]["agent_performance"] = "measured"
    assert not score(fabricated)["cases"][0]["valid"]
    missing_counter = copy.deepcopy(correct)
    for dimension in missing_counter["java-reference"]["dimensions"].values():
        dimension["counterevidence"] = []
    assert not score(missing_counter)["cases"][0]["checks"]["counterevidence"]
    print("Readiness report scorer and producer self-tests passed. No model evaluated.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    if not args.self_test and args.predictions is None:
        parser.error("provide --self-test or --predictions")
    if args.self_test:
        self_test()
    if args.predictions:
        try:
            spec = importlib.util.spec_from_file_location("policy_reader", REPO / "harnesses/architecture-policy/engine.py")
            reader = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(reader)
            result = score(reader.GO.read_graph(args.predictions, object_pairs_hook=reader.reject_duplicate_keys))
        except (OSError, UnicodeError, ValueError, TypeError, RecursionError) as error:
            parser.error(str(error))
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
