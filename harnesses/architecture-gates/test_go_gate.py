"""Exercise the real analyzer and policy CLI on synthetic fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
ANALYZER = ROOT / "plugins/dependency-analyzer/analyzer.py"
ENGINE = ROOT / "harnesses/architecture-policy/engine.py"
FIXTURES = ROOT / "harnesses/go-architecture/fixtures"
DATE = "2026-12-12"  # Reproducible synthetic tests only.


def policy(module):
    return {"schema_version": 1, "rules": [{
        "id": "DOMAIN-001", "kind": "go-import-boundary", "language": "go",
        "source": f"example.org/{module}/domain",
        "forbidden": f"example.org/{module}/infrastructure",
    }], "exceptions": []}


def exception(expires):
    return {"id": "EX-1", "rule_id": "DOMAIN-001",
            "source": "go:example.org/bad/domain",
            "target": "go:example.org/bad/infrastructure", "rationale": "migration",
            "owner": "team", "approval": "review-123", "expires": expires}


class GoGateTest(unittest.TestCase):
    def graph(self, fixture):
        result = subprocess.run([sys.executable, str(ANALYZER), str(FIXTURES / fixture)],
                                capture_output=True, text=True, check=False, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def gate(self, graph, config, raw=None):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            graph_file = directory / "graph.json"
            policy_file = directory / "policy.json"
            graph_file.write_text(json.dumps(graph), encoding="utf-8")
            policy_file.write_text(raw if raw is not None else json.dumps(config), encoding="utf-8")
            command = [sys.executable, str(ENGINE), "--policy", str(policy_file),
                       "--graph", str(graph_file), "--date", DATE]
            first = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
            second = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
            self.assertEqual((first.returncode, first.stdout, first.stderr),
                             (second.returncode, second.stdout, second.stderr))
            return first

    def test_compliant_fixture_passes(self):
        result = self.gate(self.graph("good"), policy("good"))
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["decision"], "pass")
        self.assertEqual(data["rules"][0]["findings"], [])

    def test_violation_blocks_with_evidence(self):
        result = self.gate(self.graph("bad"), policy("bad"))
        self.assertEqual(result.returncode, 1, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["decision"], "violation")
        finding = data["rules"][0]["findings"][0]
        self.assertEqual(finding["evidence"], ["domain/order.go"])
        self.assertFalse(finding["suppressed"])

    def test_incomplete_evidence_blocks_even_with_violation(self):
        graph = self.graph("bad")
        graph["unresolved_imports"].append({"source": "go:example.org/bad/domain", "import": "fmt", "kind": "unknown", "classification_evidence": None, "files": ["domain/order.go"]})
        result = self.gate(graph, policy("bad"))
        self.assertEqual(result.returncode, 2, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["decision"], "incomplete")
        self.assertEqual(data["rules"][0]["unresolved_in_source"][0]["import"], "fmt")
        self.assertFalse(data["rules"][0]["findings"][0]["suppressed"])

    def test_expired_exception_blocks_and_valid_exception_is_audited(self):
        graph = self.graph("bad")
        config = policy("bad")
        for expiry, code, status, suppressed in [
            ("2026-12-11", 1, "expired", False),
            ("2026-12-12", 0, "applied", True),
        ]:
            with self.subTest(expiry=expiry):
                config["exceptions"] = [exception(expiry)]
                result = self.gate(graph, config)
                self.assertEqual(result.returncode, code, result.stderr)
                data = json.loads(result.stdout)
                self.assertEqual(data["exceptions"][0]["status"], status)
                self.assertEqual(data["rules"][0]["findings"][0]["suppressed"], suppressed)

    def test_malformed_input_blocks_without_partial_output(self):
        result = self.gate(self.graph("bad"), None, raw="{")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr)

    def test_missing_scope_blocks(self):
        result = self.gate(self.graph("good"), policy("bad"))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(json.loads(result.stdout)["decision"], "incomplete")


if __name__ == "__main__":
    unittest.main()
