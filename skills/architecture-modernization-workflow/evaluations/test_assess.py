import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from assess import assess

spec = importlib.util.spec_from_file_location("roi_fixtures", ROOT / "skills/architecture-improvement-roi/evaluations/test_prioritize.py")
fixtures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixtures)


def manifest(directory, language="go"):
    reports = fixtures.evidence_reports(directory)
    source = next(x for x in reports if x["id"] == language)
    source["report"]["scope"]["constraints"] = ["Preserve current behavior."]
    graph = json.loads((directory / (language + "-graph.json")).read_text(encoding="utf-8"))
    metrics = json.loads((directory / (language + "-metrics.json")).read_text(encoding="utf-8"))
    scope_root = "reference-applications/go" if language == "go" else "reference-applications/java/src/main"
    test_path = ("reference-applications/go/domain/quote_test.go" if language == "go" else
                 "reference-applications/java/src/test/java/org/aek/reference/QuoteServiceTest.java")
    requirement = {"id": "R1", "statement": "Preserve quote amounts and receipt text."}
    return {
        "schema_version": 1,
        "scope": {"root": scope_root, "revision": "synthetic-reference",
                  "language": language, "graph_scope": scope_root, "metrics_scope": scope_root},
        "business": {"objectives": ["Maintain the quote workflow."], "requirements": [requirement],
                     "invariants": ["Keep discounts and receipts unchanged."],
                     "constraints": ["Preserve current behavior."],
                     "existing_tests": [test_path],
                     "unknowns": ["Production workloads and runtime effects are unavailable."]},
        "graph": graph, "metrics": metrics,
        "prioritization": {"schema_version": 1, "reports": [source],
                           "candidates": [fixtures.candidate("GO-CANDIDATE", language)]},
        "target_design": {"kind": "equivalent",
                          "artifact": {"languages": [language], "requirements": [requirement],
                                       "constraints": ["Preserve current behavior."],
                                       "summary": "Proposed local quote boundary.",
                                       "tradeoffs": ["Small local change, no new service."]},
                          "applicability": {"status": "applicable", "scope_fit": "Caller reviewed fixture scope.",
                                            "business_fit": "Caller matched quote behavior.",
                                            "tradeoffs": ["Preserve current receipt output."]}},
        "alternatives": {"meaningful": True, "rationale": "Compare proportionate choices.",
                         "options": [{"kind": "keep", "description": "Keep current behavior.", "tradeoffs": "Debt remains."},
                                     {"kind": "local", "description": "Review a local change.", "tradeoffs": "Requires verification."},
                                     {"kind": "larger", "description": "Consider larger restructuring.", "tradeoffs": "Greater uncertainty."}]},
        "risks": [{"id": "RISK-1", "classification": "hypothesis", "statement": "A change could alter discount or receipt behavior.",
                   "mitigation": "Run the original functional tests after approval.", "report_id": language, "evidence_ids": ["E1"]}],
        "decisions": [{"id": "ADR-CANDIDATE", "status": "proposed", "option": "local",
                       "rationale": "Review a bounded option before any approved change.", "report_id": language,
                       "evidence_ids": ["E1", "E2"]}],
        "plan": [{"id": "STEP-1", "candidate_id": "GO-CANDIDATE", "finding_id": "AR-BOUNDARY",
                  "prerequisites": "Human approval and verified immutable baseline.",
                  "functional_acceptance": "Original quote and storage tests pass unchanged.",
                  "architecture_check": ("Run Java ArchUnit; Java finding-level ratchets are unavailable." if language == "java"
                                         else "Run the existing Go policy and fitness checks."),
                  "expected_metric_direction": "non_increasing", "rollback": "Revert the approved change.",
                  "stop_conditions": "Stop on behavior, evidence or policy mismatch."}],
        "approval": {"plan": {"status": "proposed", "reference": "No plan approval."},
                     "execution": {"status": "proposed", "reference": "No execution approval."}},
    }


class AssessmentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.data = manifest(Path(cls.temp.name))

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_read_only_handoff_and_independent_entry(self):
        data = copy.deepcopy(self.data)
        result = assess(data)
        self.assertEqual(result["mode"], "planning_only")
        self.assertEqual(result["actual_results"]["functional"], "not_run")
        self.assertEqual(result["approval"]["execution"]["status"], "proposed")
        self.assertEqual(result["backlog"]["groups"][0]["candidates"][0]["state"], "ready")
        self.assertEqual(result["remaining_debt"][0]["finding_id"], "AR-BOUNDARY")
        self.assertEqual(result["target_status"], "caller_assessed")
        self.assertEqual(data, self.data)
        data["target_design"] = {"kind": "none", "artifact": None, "applicability": None}
        self.assertEqual(assess(data)["target_status"], "not_supplied")
        self.assertEqual(assess(data)["actual_results"]["behavior"], "not_verified")
        data["risks"], data["decisions"] = [], []
        self.assertEqual(assess(data)["risks"], [])

    def test_java_reference_assessment(self):
        data = manifest(Path(self.temp.name), "java")
        result = assess(data)
        self.assertEqual(result["scope"]["language"], "java")
        self.assertEqual(result["backlog"]["groups"][0]["candidates"][0]["state"], "ready")
        self.assertEqual(result["actual_results"]["architecture"], "not_run")

    def test_existing_design_contract_and_mismatch(self):
        data = copy.deepcopy(self.data)
        artifact = json.loads((ROOT / "skills/architecture-design-workflow/examples/design.json").read_text(encoding="utf-8"))
        artifact["scenario"] = "synthetic-quote-target"
        artifact["scope"]["context"] = "Synthetic quote modernization target."
        artifact["business_objectives"] = ["Maintain the quote workflow."]
        artifact["requirements"][0]["statement"] = "Preserve quote amounts and receipt text."
        artifact["requirements"][1]["statement"] = "Preserve in-memory quote storage and retrieval."
        artifact["invariants"] = ["Keep discounts and receipts unchanged."]
        artifact["constraints"] = [{"id": "C1", "statement": "Preserve current behavior.", "evidence_ids": ["E1"]}]
        artifact["evidence"][0] = {"id": "E1", "path": "reference-applications/README.md",
                                   "fact": "The synthetic quote behavior and boundary are documented."}
        artifact["components"][0]["responsibility"] = "Calculate and validate quote values."
        artifact["components"][0]["data_ownership"] = "Owns the quote value."
        artifact["components"][1]["responsibility"] = "Store quote values in memory."
        artifact["components"][1]["data_ownership"] = "Owns the in-memory quote mapping."
        artifact["contracts"][0]["statement"] = "Return the stored quote for an existing ID."
        data["business"]["requirements"] = [{"id": x["id"], "statement": x["statement"]} for x in artifact["requirements"]]
        data["business"]["constraints"] = [x["statement"] for x in artifact["constraints"]]
        data["target_design"]["kind"] = "aek-031"
        data["target_design"]["artifact"] = artifact
        self.assertEqual(assess(data)["target_status"], "caller_assessed")
        artifact["scope"]["languages"] = ["java"]
        with self.assertRaisesRegex(ValueError, "scope"):
            assess(data)
        artifact["scope"]["languages"] = ["go"]
        artifact["requirements"][0]["statement"] = "Different business behavior."
        with self.assertRaisesRegex(ValueError, "requirements"):
            assess(data)

    def test_missing_prerequisites_and_incompatible_evidence(self):
        for change in ("business", "scope", "digest", "readiness", "language"):
            data = copy.deepcopy(self.data)
            if change == "business":
                data["business"]["constraints"] = []
            elif change == "scope":
                data["scope"]["metrics_scope"] = "another"
            elif change == "digest":
                data["metrics"]["provenance"]["graph_sha256"] = "0" * 64
            elif change == "readiness":
                data["prioritization"]["reports"][0]["report"]["scope"]["graph_identity"] = "sha256:" + "0" * 64
            else:
                data["scope"]["language"] = "java"
            with self.subTest(change=change), self.assertRaises(ValueError):
                assess(data)
        data = copy.deepcopy(self.data)
        data["target_design"]["applicability"]["status"] = "unknown"
        self.assertEqual(assess(data)["target_status"], "unverified")
        data["target_design"]["applicability"]["status"] = "incompatible"
        with self.assertRaisesRegex(ValueError, "marked incompatible"):
            assess(data)

    def test_blocked_candidate_is_not_promoted_by_plan(self):
        data = copy.deepcopy(self.data)
        data["prioritization"]["candidates"][0]["constraints"]["security"]["status"] = "blocked"
        item = assess(data)["backlog"]["groups"][0]["candidates"][0]
        self.assertEqual(item["state"], "blocked")
        self.assertIsNone(item["rank"])
        data["approval"]["plan"]["status"] = "approved"
        data["approval"]["execution"]["status"] = "approved"
        with self.assertRaisesRegex(ValueError, "ready candidates"):
            assess(data)

    def test_approved_execution_rejects_conflicting_business_context(self):
        approved = copy.deepcopy(self.data)
        approved["approval"]["plan"]["status"] = "approved"
        approved["approval"]["execution"]["status"] = "approved"
        self.assertEqual(assess(approved)["approval"]["execution"]["status"], "approved")
        for change in ("new_constraint", "conflicting_constraint", "stale_readiness", "target_extra"):
            data = copy.deepcopy(approved)
            if change == "new_constraint":
                data["business"]["constraints"].append("No changes to receipt format.")
                data["target_design"]["artifact"]["constraints"].append("No changes to receipt format.")
            elif change == "conflicting_constraint":
                data["business"]["constraints"] = ["Change the receipt format."]
                data["target_design"]["artifact"]["constraints"] = ["Change the receipt format."]
            elif change == "stale_readiness":
                data["prioritization"]["reports"][0]["report"]["scope"]["constraints"].append("Keep the existing receipt format.")
            else:
                data["target_design"]["artifact"]["constraints"].append("Change the receipt format.")
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "constraints"):
                assess(data)

        reordered = copy.deepcopy(approved)
        constraints = ["Preserve current behavior.", "Keep receipt format."]
        reordered["business"]["constraints"] = constraints
        reordered["prioritization"]["reports"][0]["report"]["scope"]["constraints"] = list(reversed(constraints))
        reordered["target_design"]["artifact"]["constraints"] = constraints
        self.assertEqual(assess(reordered)["mode"], "planning_only")

        multiple = copy.deepcopy(approved)
        second = copy.deepcopy(multiple["prioritization"]["reports"][0])
        second["id"] = "second-report"
        multiple["prioritization"]["reports"].append(second)
        self.assertEqual(assess(multiple)["mode"], "planning_only")
        second["report"]["scope"]["constraints"] = ["Conflicting second report."]
        with self.assertRaisesRegex(ValueError, "readiness and modernization business constraints mismatch"):
            assess(multiple)

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "conflict.json"
            approved["business"]["constraints"].append("New business constraint.")
            path.write_text(json.dumps(approved), encoding="utf-8")
            result = subprocess.run([sys.executable, str(HERE / "assess.py"), "--input", str(path)],
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual((result.returncode, result.stdout), (2, ""))
            self.assertIn("constraints mismatch", result.stderr)

    def test_missing_readiness_and_unsupported_review_are_not_promoted(self):
        data = copy.deepcopy(self.data)
        data["prioritization"]["reports"][0]["report"]["scope"]["artifact_status"] = "incompatible"
        item = assess(data)["backlog"]["groups"][0]["candidates"][0]
        self.assertEqual(item["state"], "deferred")
        self.assertIsNone(item["rank"])
        data = copy.deepcopy(self.data)
        data["risks"][0]["classification"] = "observed"
        data["risks"][0]["evidence_ids"] = []
        with self.assertRaisesRegex(ValueError, "review evidence"):
            assess(data)

    def test_cli_and_absent_execution_authorization(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "manifest.json"
            path.write_text(json.dumps(self.data), encoding="utf-8")
            command = [sys.executable, str(HERE / "assess.py"), "--input", str(path)]
            first = subprocess.run(command, capture_output=True, text=True, timeout=30)
            second = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(first.stdout, second.stdout)
            self.assertEqual(json.loads(first.stdout)["actual_results"]["behavior"], "not_verified")
            path.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
            bad = subprocess.run(command, capture_output=True, text=True, timeout=30)
            self.assertEqual((bad.returncode, bad.stdout), (2, ""))
            no_approval = subprocess.run([sys.executable,
                str(HERE / "evaluations/reviewer/verify_synthetic.py"), "--language", "go"],
                capture_output=True, text=True, timeout=30)
            self.assertEqual((no_approval.returncode, no_approval.stdout), (2, ""))
            self.assertIn("approve-synthetic", no_approval.stderr)
            no_baseline_review = subprocess.run([sys.executable,
                str(HERE / "evaluations/reviewer/verify_synthetic.py"), "--language", "go", "--approve-synthetic"],
                capture_output=True, text=True, timeout=30)
            self.assertEqual((no_baseline_review.returncode, no_baseline_review.stdout), (2, ""))
            self.assertIn("review-baseline", no_baseline_review.stderr)

    def test_documented_planning_example(self):
        generated = subprocess.run([sys.executable, str(HERE / "evaluations/example_input.py"),
                                    "--language", "go"], capture_output=True, text=True, timeout=30)
        self.assertEqual(generated.returncode, 0, generated.stderr)
        report = assess(json.loads(generated.stdout))
        self.assertEqual(report["actual_results"]["behavior"], "not_verified")
        self.assertEqual(report["scope"]["language"], "go")


if __name__ == "__main__":
    unittest.main()
