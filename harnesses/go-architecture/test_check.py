import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check import check

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def analyzer():
    spec = importlib.util.spec_from_file_location(
        "dependency_analyzer", REPO / "plugins/dependency-analyzer/analyzer.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BoundaryTest(unittest.TestCase):
    def test_real_graphs_and_literal_false_positive(self):
        scanner = analyzer()
        for name, expected in (("good", "pass"), ("bad", "violation")):
            graph = scanner.analyze(ROOT / "fixtures" / name)
            result = check(graph, "DOMAIN-001", f"example.org/{name}/domain",
                           f"example.org/{name}/infrastructure")
            self.assertEqual(result, check(graph, "DOMAIN-001", f"example.org/{name}/domain",
                                           f"example.org/{name}/infrastructure"))
            self.assertEqual(result["status"], expected)
            self.assertEqual(len(result["violations"]), 0 if name == "good" else 1)
            if name == "bad":
                finding = result["violations"][0]
                self.assertEqual(finding["rule_id"], "DOMAIN-001")
                self.assertEqual(finding["evidence"], ["domain/order.go"])

    def test_missing_scope_unresolved_and_invalid_graphs(self):
        graph = analyzer().analyze(ROOT / "fixtures" / "good")
        args = ("DOMAIN-001", "example.org/good/domain", "example.org/good/infrastructure")
        with self.assertRaisesRegex(ValueError, "scopes"):
            check(graph, args[0], "example.org/missing", args[2])
        missing = copy.deepcopy(graph)
        missing["unresolved_imports"].append({"source": "go:example.org/good/domain", "import": "fmt", "kind": "unknown", "classification_evidence": None, "files": ["domain/order.go"]})
        self.assertEqual(check(missing, *args)["status"], "incomplete")
        for invalid in ({}, {**graph, "schema_version": 1}, {**graph, "nodes": []},
                        {**graph, "edges": [{"source": [], "target": "go:x"}]}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                check(invalid, *args)
        with self.assertRaises(ValueError):
            check(graph, args[0], "../escape", args[2])

    def test_prefix_boundary_is_not_a_textual_prefix(self):
        graph = analyzer().analyze(ROOT / "fixtures/good")
        graph["nodes"].append("go:example.org/good/infrastructure_extra")
        graph["edges"].append({
            "source": "go:example.org/good/domain",
            "target": "go:example.org/good/infrastructure_extra",
            "kind": "static-import",
            "evidence": ["domain/order.go"],
        })
        result = check(graph, "DOMAIN-001", "example.org/good/domain",
                       "example.org/good/infrastructure")
        self.assertEqual(result["status"], "pass")

    def test_cli_exit_codes_and_no_partial_invalid_output(self):
        scanner = analyzer()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "graph.json"
            good = scanner.analyze(ROOT / "fixtures/good")
            path.write_text(json.dumps(good), encoding="utf-8")
            good_command = [sys.executable, str(ROOT / "check.py"), str(path),
                            "--rule-id", "DOMAIN-001", "--source", "example.org/good/domain",
                            "--forbidden", "example.org/good/infrastructure"]
            result = subprocess.run(good_command, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)["status"], "pass")
            self.assertEqual(result.stdout, subprocess.run(
                good_command, capture_output=True, text=True, check=True).stdout)
            command = [sys.executable, str(ROOT / "check.py"), str(path),
                       "--rule-id", "DOMAIN-001", "--source", "example.org/bad/domain",
                       "--forbidden", "example.org/bad/infrastructure"]
            graph = scanner.analyze(ROOT / "fixtures/bad")
            path.write_text(json.dumps(graph), encoding="utf-8")
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["status"], "violation")
            graph["unresolved_imports"].append({"source": "go:example.org/bad/domain", "import": "fmt", "kind": "unknown", "classification_evidence": None, "files": ["domain/order.go"]})
            path.write_text(json.dumps(graph), encoding="utf-8")
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)["status"], "incomplete")
            path.write_text("{", encoding="utf-8")
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
