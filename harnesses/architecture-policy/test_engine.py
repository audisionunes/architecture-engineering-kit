import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from engine import evaluate, validate_policy

ROOT = Path(__file__).resolve().parents[2]


def scanner():
    spec = importlib.util.spec_from_file_location("dependency_analyzer", ROOT / "plugins/dependency-analyzer/analyzer.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def policy():
    return {"schema_version": 1, "rules": [
        {"id": "DOMAIN-001", "kind": "go-import-boundary", "language": "go",
         "source": "example.org/bad/domain", "forbidden": "example.org/bad/infrastructure"}
    ], "exceptions": []}


def exception():
    return {"id": "EX-1", "rule_id": "DOMAIN-001", "source": "go:example.org/bad/domain",
            "target": "go:example.org/bad/infrastructure", "rationale": "migration",
            "owner": "team", "approval": "review-123", "expires": "2026-12-31"}


class PolicyTest(unittest.TestCase):
    def setUp(self):
        self.graph = scanner().analyze(ROOT / "harnesses/go-architecture/fixtures/bad")

    def test_real_violation_and_exception_audit(self):
        result = evaluate(policy(), self.graph, "2026-12-12")
        self.assertEqual(result["decision"], "violation")
        finding = result["rules"][0]["findings"][0]
        self.assertEqual(finding["evidence"], ["domain/order.go"])
        self.assertFalse(finding["suppressed"])
        self.assertEqual(result, evaluate(policy(), self.graph, "2026-12-12"))
        p = policy()
        p["exceptions"] = [exception()]
        result = evaluate(p, self.graph, "2026-12-31")
        self.assertEqual(result["decision"], "pass")
        self.assertTrue(result["rules"][0]["findings"][0]["suppressed"])
        self.assertEqual(result["exceptions"][0]["status"], "applied")
        self.assertEqual(evaluate(p, self.graph, "2027-01-01")["exceptions"][0]["status"], "expired")
        self.assertEqual(evaluate(p, self.graph, "2027-01-01")["decision"], "violation")

    def test_incomplete_takes_precedence_and_cannot_be_suppressed(self):
        graph = copy.deepcopy(self.graph)
        graph["unresolved_imports"].append({"source": "go:example.org/bad/domain", "import": "fmt", "kind": "unknown", "classification_evidence": None, "files": ["domain/order.go"]})
        p = policy()
        p["exceptions"] = [exception()]
        result = evaluate(p, graph, "2026-12-12")
        self.assertEqual(result["decision"], "incomplete")
        self.assertTrue(result["rules"][0]["findings"][0]["suppressed"])
        self.assertEqual(result["rules"][0]["unresolved_in_source"][0]["import"], "fmt")
        p["exceptions"] = []
        result = evaluate(p, graph, "2026-12-12")
        self.assertEqual(result["decision"], "incomplete")
        self.assertFalse(result["rules"][0]["findings"][0]["suppressed"])

    def test_missing_scope_and_unmatched_exception(self):
        graph = scanner().analyze(ROOT / "harnesses/go-architecture/fixtures/good")
        result = evaluate(policy(), graph, "2026-12-12")
        self.assertEqual(result["decision"], "incomplete")
        p = policy()
        p["exceptions"] = [exception()]
        graph = copy.deepcopy(self.graph)
        graph["edges"] = []
        self.assertEqual(evaluate(p, graph, "2026-12-12")["exceptions"][0]["status"], "unmatched")

    def test_malformed_policy_and_broad_exceptions(self):
        p = policy()
        invalids = [None, {}, {**p, "schema_version": 2}, {**p, "schema_version": True},
                    {**p, "rules": p["rules"] * 2},
                    {**p, "rules": [{**p["rules"][0], "kind": "shell"}]},
                    {**p, "rules": [{**p["rules"][0], "command": "run"}]},
                    {**p, "exceptions": [{**exception(), "source": "go:example.org/bad/*"}]},
                    {**p, "exceptions": [exception(), exception()]},
                    {**p, "exceptions": [{**exception(), "expires": "20261231"}]}]
        for value in invalids:
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_policy(value)
        with self.assertRaises(ValueError):
            evaluate(p, self.graph, "today")

    def test_multiple_rules_and_cli_exit_codes(self):
        p = policy()
        p["rules"].append({"id": "MISSING-2", "kind": "go-import-boundary", "language": "go",
                           "source": "example.org/missing", "forbidden": "example.org/bad/infrastructure"})
        result = evaluate(p, self.graph, "2026-12-12")
        self.assertEqual(result["decision"], "incomplete")
        self.assertEqual([r["status"] for r in result["rules"]], ["violation", "incomplete"])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            policy_file, graph_file = root / "policy.json", root / "graph.json"
            command = [sys.executable, str(Path(__file__).with_name("engine.py")),
                       "--policy", str(policy_file), "--graph", str(graph_file), "--date", "2026-12-12"]
            graph_file.write_text(json.dumps(self.graph), encoding="utf-8")
            for value, expected in ((policy(), 1), (p, 2), ({**policy(), "exceptions": [exception()]}, 0)):
                policy_file.write_text(json.dumps(value), encoding="utf-8")
                run = subprocess.run(command, capture_output=True, text=True, check=False)
                self.assertEqual(run.returncode, expected, run.stderr)
                self.assertEqual(run.stdout, subprocess.run(command, capture_output=True, text=True).stdout)
            policy_file.write_text("{", encoding="utf-8")
            run = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual((run.returncode, run.stdout), (2, ""))

    def test_cli_rejects_duplicate_keys_at_any_depth(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            policy_file, graph_file = root / "policy.json", root / "graph.json"
            command = [sys.executable, str(Path(__file__).with_name("engine.py")),
                       "--policy", str(policy_file), "--graph", str(graph_file), "--date", "2026-12-12"]
            valid_policy = {**policy(), "exceptions": [exception()]}
            cases = [
                ("policy", json.dumps(valid_policy).replace('"id": "DOMAIN-001"', '"id": "OTHER", "id": "DOMAIN-001"')),
                ("policy", json.dumps(valid_policy).replace('"expires": "2026-12-31"', '"expires": "2025-01-01", "expires": "2026-12-31"')),
                ("graph", json.dumps(self.graph).replace('"schema_version": 2', '"schema_version": 1, "schema_version": 2')),
            ]
            for kind, content in cases:
                with self.subTest(kind=kind, content=content):
                    original = json.dumps(valid_policy if kind == "policy" else self.graph)
                    self.assertNotEqual(content, original, "duplicate-key fixture was not constructed")
                    policy_file.write_text(json.dumps(valid_policy), encoding="utf-8")
                    graph_file.write_text(json.dumps(self.graph), encoding="utf-8")
                    (policy_file if kind == "policy" else graph_file).write_text(content, encoding="utf-8")
                    run = subprocess.run(command, capture_output=True, text=True, check=False)
                    self.assertEqual(run.returncode, 2)
                    self.assertEqual(run.stdout, "")
                    self.assertIn("duplicate", run.stderr.lower())


if __name__ == "__main__":
    unittest.main()
