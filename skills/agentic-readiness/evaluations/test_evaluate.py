import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from evaluate import CASES, oracle, score, validate

SCRIPT = Path(__file__).with_name("evaluate.py")


def reports():
    return {c["id"]: oracle(c, "unknown" if c["artifact_status"] == "missing" else "sha256:" + "a" * 64,
                            "unknown" if c["artifact_status"] == "missing" else "sha256:" + "b" * 64)
            for c in CASES}


class ReportTest(unittest.TestCase):
    def test_example_and_negative_structure(self):
        report = json.loads((SCRIPT.parents[1] / "examples/go-report.json").read_text(encoding="utf-8"))
        validate(report)
        for change in ("absolute-path", "unknown-evidence", "duplicate-id", "missing-unknowns", "measured"):
            bad = copy.deepcopy(report)
            if change == "absolute-path":
                bad["evidence"][0]["path"] = "../outside"
            elif change == "unknown-evidence":
                bad["findings"][0]["evidence_ids"] = ["NOT-FOUND"]
            elif change == "duplicate-id":
                bad["findings"].append(copy.deepcopy(bad["findings"][0]))
            elif change == "missing-unknowns":
                bad["dimensions"]["guardrails"]["unknowns"] = []
            else:
                bad["dimensions"]["context_efficiency"]["agent_performance"] = "measured"
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate(bad)

    def test_case_expectations_detect_false_positives_and_missing_data(self):
        predictions = reports()
        self.assertTrue(all(x["valid"] and all(x["checks"].values()) for x in score(predictions)["cases"]))
        predictions["go-compliant-guardrails"]["disposition"] = "investigate"
        self.assertFalse(score(predictions)["cases"][-1]["checks"]["disposition"])
        predictions = reports()
        predictions["missing-inputs"]["scope"]["artifact_status"] = "compatible_unverified"
        self.assertFalse(score(predictions)["cases"][2]["valid"])

    def test_cli_deterministic_and_rejects_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "reports.json"
            path.write_text(json.dumps(reports()), encoding="utf-8")
            command = [sys.executable, str(SCRIPT), "--predictions", str(path)]
            first = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
            second = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual((first.stdout, first.stderr), (second.stdout, second.stderr))
            path.write_text('{"java-reference": {}, "java-reference": {}}', encoding="utf-8")
            bad = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
            self.assertEqual(bad.returncode, 2)
            self.assertEqual(bad.stdout, "")
            self.assertIn("duplicate", bad.stderr.lower())


if __name__ == "__main__":
    unittest.main()
