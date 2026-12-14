import copy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "prioritize.py"
ROOT = SCRIPT.parents[2]
spec = importlib.util.spec_from_file_location("roi", SCRIPT)
roi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(roi)
fixture_spec = importlib.util.spec_from_file_location("readiness_fixtures", ROOT / "skills/agentic-readiness/evaluations/evaluate.py")
fixtures = importlib.util.module_from_spec(fixture_spec)
fixture_spec.loader.exec_module(fixtures)


def invoke(*args):
    result = subprocess.run([sys.executable, *map(str, args)], capture_output=True,
                            text=True, timeout=30, check=False)
    if result.returncode:
        raise AssertionError((result.returncode, result.stdout, result.stderr))
    return result.stdout


def evidence_reports(directory):
    output = []
    for case_id, language in (("java-reference", "java"), ("go-reference", "go")):
        case = next(c for c in fixtures.CASES if c["id"] == case_id)
        graph = json.loads(invoke(ROOT / "plugins/dependency-analyzer/analyzer.py", ROOT / case["root"]))
        graph_path = directory / (language + "-graph.json")
        metrics_path = directory / (language + "-metrics.json")
        graph_path.write_text(json.dumps(graph), encoding="utf-8")
        metrics = json.loads(invoke(ROOT / "plugins/architecture-metrics/metrics.py", graph_path,
                                    "--snapshot", "synthetic-reference"))
        metrics_path.write_text(json.dumps(metrics), encoding="utf-8")
        result = json.loads(invoke(ROOT / "skills/modularity-analysis/verify_evidence.py",
                                   graph_path, metrics_path, "--snapshot", "synthetic-reference",
                                   "--graph-scope", case["root"], "--metrics-scope", case["root"]))
        assert result["consistent"] and graph["schema_version"] == metrics["schema_version"] == 2
        expected = (("java:org.aek.reference.domain", "java:org.aek.reference.infrastructure",
                     "java/org/aek/reference/domain/QuoteService.java") if language == "java" else
                    ("go:example.org/aek/reference-go/domain", "go:example.org/aek/reference-go/audit",
                     "domain/quote.go"))
        assert any(e["source"] == expected[0] and e["target"] == expected[1]
                   and expected[2] in e["evidence"] for e in graph["edges"])
        measured = next(p for p in metrics["packages"] if p["package"] == expected[0])
        assert (measured["ca"], measured["ce"], measured["instability"]) == (1, 1, 0.5)
        assert all((ROOT / path).is_file() for path in case["evidence_paths"])
        assert "QUOTE-BOUNDARY" in (ROOT / "reference-applications/README.md").read_text(encoding="utf-8")
        report = fixtures.oracle(case, fixtures.artifact_hash(graph), fixtures.artifact_hash(metrics))
        report["scope"]["revision"] = "synthetic-reference"
        report["scope"]["workflow"] = "quote maintenance"
        report["evidence"][0]["fact"] = "Reference documentation declares the fixture boundary."
        report["evidence"][1]["fact"] = "Source imports a package across the documented boundary."
        report["evidence"][2]["fact"] = "Functional test source is present; execution is not implied."
        task_evidence = ROOT / "skills/architecture-improvement-roi/evaluations/fixtures/task-evidence.md"
        assert task_evidence.is_file()
        report["evidence"].append({"id": "E4",
            "path": "skills/architecture-improvement-roi/evaluations/fixtures/task-evidence.md",
            "artifact": "source:synthetic-fixture", "scope": "synthetic-evaluation",
            "fact": "Fictional maintainer-supplied ordinal assumptions, not measured outcomes."})
        output.append({"id": language, "repository": "synthetic-" + language,
                       "task_scope": "quote maintenance", "convention": roi.CONVENTION,
                       "provenance": {"status": "confirmed_by_caller", "reference": "synthetic source and producer evidence"},
                       "comparability": {"status": "confirmed_by_caller", "rationale": "Synthetic matched quote-maintenance scenario."},
                       "report": report})
    return output


def estimate(level):
    return {"level": level, "rationale": "Synthetic directional judgment; not a measured outcome.",
            "evidence_ids": [] if level == "unknown" else ["E4"]}


def candidate(cid, report, impact="high", frequency="high", confidence="high", effort="low"):
    return {"id": cid, "report_id": report, "finding_id": "AR-BOUNDARY",
            "estimates": {"impact": estimate(impact), "frequency": estimate(frequency),
                          "confidence": estimate(confidence), "effort": estimate(effort)},
            "risk": {"level": "medium", "rationale": "Synthetic uncertainty; review before action.", "evidence_ids": ["E4"]},
            "reversibility": {"status": "reversible", "rationale": "A small approved experiment can be reverted.", "evidence_ids": ["E4"]},
            "dependencies": [],
            "constraints": {"security": {"status": "clear", "rationale": "Synthetic scope only.", "evidence_ids": ["E4"]},
                            "business": {"status": "clear", "rationale": "Preserve quote behavior.", "evidence_ids": ["E4"]}},
            "verification": "Run approved functional and boundary checks.",
            "next_experiment": "Review a small reversible proposal after approval.",
            "keep": "Retain current behavior while gathering evidence.",
            "defer": "Defer until prerequisites are resolved."}


class PrioritizeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.reports = evidence_reports(Path(cls.temp.name))

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        self.data = {"schema_version": 1, "reports": copy.deepcopy(self.reports), "candidates": []}

    def test_cross_repository_directional_order_and_evidence(self):
        self.data["candidates"] = [candidate("expensive", "java", "low", "low", "low", "high"),
                                   candidate("small", "go")]
        report = roi.prioritize(self.data)
        items = report["groups"][0]["candidates"]
        self.assertEqual([x["id"] for x in items], ["small", "expensive"])
        self.assertEqual([x["rank"] for x in items], [1, 2])
        self.assertEqual(items[0]["ordinal_heuristic"], {"numerator": 27, "denominator": 1})
        self.assertEqual(items[0]["source"]["scope"]["revision"], "synthetic-reference")
        self.assertTrue(items[0]["source"]["report_sha256"].startswith("sha256:"))
        self.assertTrue(items[0]["supplied_evidence"])
        self.assertEqual(report["financial_roi"], "not calculated")
        self.assertEqual(report, roi.prioritize(copy.deepcopy(self.data)))

    def test_ties_and_sensitivity(self):
        a = candidate("A", "go", "high", "medium", "low", "low")
        b = candidate("B", "java", "medium", "high", "low", "low")
        self.data["candidates"] = [b, a]
        items = roi.prioritize(self.data)["groups"][0]["candidates"]
        self.assertEqual([(x["id"], x["rank"]) for x in items], [("A", 1), ("B", 1)])
        b["estimates"]["confidence"] = estimate("medium")
        items = roi.prioritize(self.data)["groups"][0]["candidates"]
        self.assertEqual([(x["id"], x["rank"]) for x in items], [("B", 1), ("A", 2)])

    def test_unknown_and_blocking_constraints(self):
        missing = candidate("missing", "go", frequency="unknown", effort="unknown")
        security = candidate("security", "go")
        security["constraints"]["security"]["status"] = "blocked"
        business = candidate("business", "java")
        business["constraints"]["business"]["status"] = "blocked"
        dependency = candidate("dependency", "go")
        dependency["dependencies"] = [{"id": "PREREQ", "status": "pending", "rationale": "Not yet completed.", "evidence_ids": ["E1"]}]
        self.data["candidates"] = [missing, security, business, dependency]
        items = {x["id"]: x for x in roi.prioritize(self.data)["groups"][0]["candidates"]}
        self.assertEqual(items["missing"]["state"], "deferred")
        self.assertEqual(set(items["missing"]["unknowns"]), {"frequency estimate", "effort estimate"})
        for key in ("security", "business", "dependency"):
            self.assertEqual(items[key]["state"], "blocked")
            self.assertIsNone(items[key]["rank"])
            self.assertIsNone(items[key]["ordinal_heuristic"])

    def test_no_change_and_incompatible_comparisons(self):
        self.assertEqual(roi.prioritize(self.data)["groups"], [])
        self.assertTrue(roi.prioritize(self.data)["no_candidates"])
        self.data["reports"][0]["report"]["scope"]["workflow"] = "different workflow"
        self.data["candidates"] = [candidate("one", "java"), candidate("two", "go")]
        self.assertEqual(len(roi.prioritize(self.data)["groups"]), 2)
        self.data["reports"][0]["convention"] = "unknown-convention"
        groups = roi.prioritize(self.data)["groups"]
        java = next(x for g in groups for x in g["candidates"] if x["id"] == "one")
        self.assertEqual(java["state"], "deferred")
        self.assertIsNone(java["rank"])
        self.data["reports"][0]["convention"] = roi.CONVENTION
        self.data["reports"][0]["report"]["scope"]["workflow"] = "quote maintenance"
        self.data["reports"][0]["comparability"]["status"] = "unknown"
        self.assertEqual(len(roi.prioritize(self.data)["groups"]), 2)
        self.data["reports"][0]["comparability"]["status"] = "confirmed_by_caller"
        self.data["reports"][0]["report"]["scope"]["business_purpose"] = "different business purpose"
        self.assertEqual(len(roi.prioritize(self.data)["groups"]), 2)
        self.data["reports"][0]["report"]["scope"]["business_purpose"] = self.data["reports"][1]["report"]["scope"]["business_purpose"]
        self.data["reports"][0]["report"]["scope"]["constraints"] = ["different constraint"]
        self.assertEqual(len(roi.prioritize(self.data)["groups"]), 2)

    def test_incompatible_and_unverified_sources_are_deferred(self):
        self.data["candidates"] = [candidate("one", "go")]
        self.data["reports"][1]["report"]["scope"]["artifact_status"] = "incompatible"
        item = roi.prioritize(self.data)["groups"][0]["candidates"][0]
        self.assertEqual(item["state"], "deferred")
        self.assertIn("readiness artifacts missing or incompatible", item["unknowns"])
        self.data["reports"][1]["report"]["scope"]["artifact_status"] = "missing"
        self.data["reports"][1]["report"]["scope"]["graph_identity"] = "unknown"
        self.data["reports"][1]["report"]["scope"]["metrics_identity"] = "unknown"
        self.assertEqual(roi.prioritize(self.data)["groups"][0]["candidates"][0]["state"], "deferred")
        self.data["reports"][1]["report"]["scope"]["artifact_status"] = "compatible_unverified"
        self.data["reports"][1]["report"]["scope"]["graph_identity"] = "sha256:" + "a" * 64
        self.data["reports"][1]["report"]["scope"]["metrics_identity"] = "sha256:" + "b" * 64
        self.data["reports"][1]["provenance"]["status"] = "unverified"
        self.assertEqual(roi.prioritize(self.data)["groups"][0]["candidates"][0]["state"], "deferred")
        self.data["reports"][1]["provenance"]["status"] = "confirmed_by_caller"
        self.data["reports"][1]["report"]["scope"]["revision"] = "unknown"
        self.assertEqual(roi.prioritize(self.data)["groups"][0]["candidates"][0]["state"], "deferred")

    def test_unsupported_finding_is_deferred(self):
        self.data["candidates"] = [candidate("one", "go")]
        finding = self.data["reports"][1]["report"]["findings"][0]
        finding["classification"] = "hypothesis"
        finding["evidence_ids"] = []
        item = roi.prioritize(self.data)["groups"][0]["candidates"][0]
        self.assertEqual(item["state"], "deferred")
        self.assertIn("finding evidence unavailable", item["unknowns"])

    def test_missing_and_irreversible_safety_information(self):
        unknown = candidate("unknown", "go")
        unknown["risk"] = {"level": "unknown", "rationale": "Not supplied.", "evidence_ids": []}
        unknown["reversibility"] = {"status": "unknown", "rationale": "Not supplied.", "evidence_ids": []}
        unknown["constraints"]["security"] = {"status": "unknown", "rationale": "Not supplied.", "evidence_ids": []}
        unknown["dependencies"] = [{"id": "NEEDED", "status": "unknown", "rationale": "Not supplied.", "evidence_ids": []}]
        irreversible = candidate("irreversible", "java")
        irreversible["reversibility"]["status"] = "irreversible"
        self.data["candidates"] = [unknown, irreversible]
        items = {x["id"]: x for x in roi.prioritize(self.data)["groups"][0]["candidates"]}
        self.assertEqual(items["unknown"]["state"], "deferred")
        self.assertIsNone(items["unknown"]["rank"])
        self.assertEqual(items["irreversible"]["state"], "blocked")
        self.assertIn("irreversible change requires separate review", items["irreversible"]["blocked_reasons"])

    def test_malformed_and_unsupported_evidence(self):
        self.data["candidates"] = [candidate("one", "go")]
        for invalid in (
            {**self.data, "schema_version": True},
            {**self.data, "candidates": self.data["candidates"] * 2},
            {**self.data, "reports": self.data["reports"] * 2},
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                roi.prioritize(invalid)
        self.data["candidates"][0]["estimates"]["impact"]["evidence_ids"] = []
        with self.assertRaises(ValueError):
            roi.prioritize(self.data)
        self.data["candidates"][0]["estimates"]["impact"] = estimate("high")
        self.data["reports"][1]["report"]["schema_version"] = 2
        with self.assertRaisesRegex(ValueError, "report schema"):
            roi.prioritize(self.data)

    def test_cli_determinism_and_duplicate_json_rejected(self):
        self.data["candidates"] = [candidate("one", "go")]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            path.write_text(json.dumps(self.data), encoding="utf-8")
            command = [sys.executable, str(SCRIPT), "--input", str(path)]
            first = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
            second = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual((first.returncode, first.stdout, first.stderr),
                             (second.returncode, second.stdout, second.stderr))
            path.write_text('{"schema_version": 1, "schema_version": 1}', encoding="utf-8")
            invalid = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(invalid.stdout, "")
            self.assertIn("duplicate", invalid.stderr.lower())

    def test_output_limit_fails_closed(self):
        self.data["candidates"] = [candidate("one", "go")]
        previous = roi.MAX_OUTPUT_BYTES
        try:
            roi.MAX_OUTPUT_BYTES = 20
            with self.assertRaisesRegex(ValueError, "output exceeds"):
                roi.prioritize(self.data)
        finally:
            roi.MAX_OUTPUT_BYTES = previous

    def test_documented_synthetic_example(self):
        generated = invoke(Path(__file__).with_name("example_input.py"))
        data = json.loads(generated)
        result = roi.prioritize(data)
        self.assertEqual([x["id"] for x in result["groups"][0]["candidates"]],
                         ["GO-EXAMPLE", "JAVA-EXAMPLE"])
        self.assertEqual(result["financial_roi"], "not calculated")

    def test_runtime_validation_does_not_require_evaluation_assets(self):
        self.data["candidates"] = [candidate("one", "go")]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for path in ("skills/architecture-improvement-roi/prioritize.py",
                         "skills/agentic-readiness/report_contract.py",
                         "harnesses/architecture-policy/engine.py",
                         "harnesses/go-architecture/check.py"):
                dest = root / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, dest)
            input_file = root / "input.json"
            input_file.write_text(json.dumps(self.data), encoding="utf-8")
            result = subprocess.run([sys.executable, str(root / "skills/architecture-improvement-roi/prioritize.py"),
                                     "--input", str(input_file)], capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(json.loads(result.stdout)["groups"])


if __name__ == "__main__":
    unittest.main()
