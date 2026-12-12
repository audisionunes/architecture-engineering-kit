"""Regression tests for production scope and unresolved import classification."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest

from check import check

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


analyzer = load("analyzer", "plugins/dependency-analyzer/analyzer.py")
metrics = load("metrics", "plugins/architecture-metrics/metrics.py")
policy_engine = load("policy_engine", "harnesses/architecture-policy/engine.py")


class ProductionScopeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("go.mod", """module example.org/project

go 1.23
require (
    github.com/vendor/library v1.2.3
    example.org/elsewhere v1.0.0 // indirect
)
""")
        self.write("domain/a.go", '''package domain
import (
    "fmt"
    _ "github.com/vendor/library/not-proven"
)
''')
        self.write("infra/a.go", 'package infra\nimport _ "example.org/project/domain"\n')
        self.write("domain/a_test.go", 'package domain_test\nimport _ "example.org/project/infra"\n')
        self.write("testonly/only_test.go", 'package testonly_test\nimport _ "example.org/project/infra"\n')

    def write(self, path, content):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")

    def gate(self, graph):
        return check(graph, "DOMAIN", "example.org/project/domain", "example.org/project/infra")

    def test_classified_out_of_scope_and_test_cycle_excluded(self):
        graph = analyzer.analyze(self.root)
        self.assertEqual(graph, analyzer.analyze(self.root))
        self.assertEqual(graph["schema_version"], 2)
        self.assertEqual(graph["exclusions"]["go_test_files"], 2)
        self.assertNotIn("go:example.org/project/testonly", graph["nodes"])
        self.assertEqual(graph["cycles"], [])
        self.assertEqual([(e["source"], e["target"]) for e in graph["edges"]],
                         [("go:example.org/project/infra", "go:example.org/project/domain")])
        by_import = {x["import"]: x for x in graph["unresolved_imports"]}
        self.assertEqual(by_import["fmt"]["kind"], "stdlib")
        self.assertEqual(by_import["fmt"]["classification_evidence"]["inventory"], "go1.23.12")
        self.assertEqual(by_import["github.com/vendor/library/not-proven"]["kind"], "declared-external")
        self.assertEqual(by_import["github.com/vendor/library/not-proven"]["classification_evidence"]["go_mod"], "go.mod")
        result = self.gate(graph)
        self.assertEqual(result["status"], "pass")
        self.assertEqual(len(result["out_of_scope_imports"]), 2)
        policy = {"schema_version": 1, "rules": [{"id": "DOMAIN", "kind": "go-import-boundary",
                  "language": "go", "source": "example.org/project/domain",
                  "forbidden": "example.org/project/infra"}], "exceptions": []}
        evaluated = policy_engine.evaluate(policy, graph, "2026-12-12")
        self.assertEqual(evaluated["decision"], "pass")
        self.assertEqual(len(evaluated["rules"][0]["out_of_scope_imports"]), 2)
        measured = metrics.measure(graph, "r1")
        data = {p["package"]: p for p in measured["packages"]}
        self.assertEqual((data["go:example.org/project/domain"]["ca"], data["go:example.org/project/domain"]["ce"]), (1, 0))
        self.assertEqual(measured["provenance"]["uncertain_import_count"], 0)

    def test_missing_unknown_and_violation_are_not_suppressed(self):
        self.write("domain/b.go", '''package domain
import (
    _ "example.org/project/missing"
    _ "looksstandard/nope"
    _ "example.org/project/infra"
)
''')
        graph = analyzer.analyze(self.root)
        by_import = {x["import"]: x["kind"] for x in graph["unresolved_imports"]}
        self.assertEqual(by_import["example.org/project/missing"], "internal-unresolved")
        self.assertEqual(by_import["looksstandard/nope"], "unknown")
        self.assertEqual(graph["cycles"], [["go:example.org/project/domain", "go:example.org/project/infra"]])
        result = self.gate(graph)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["violations"][0]["evidence"], ["domain/b.go"])
        self.assertEqual(len(result["unresolved_in_source"]), 2)

    def test_forbidden_segment_and_forged_inventory(self):
        self.write("domain/b.go", 'package domain\nimport _ "example.org/elsewhere/infra_extra"\n')
        graph = analyzer.analyze(self.root)
        result = check(graph, "X", "example.org/project/domain", "example.org/project/infra")
        self.assertEqual(result["status"], "pass")
        fake = copy.deepcopy(graph)
        entry = fake["unresolved_imports"][0]
        entry["kind"] = "stdlib"
        entry["import"] = "fmt/not-real"
        entry["classification_evidence"] = graph["unresolved_imports"][-1]["classification_evidence"]
        with self.assertRaises(ValueError):
            self.gate(fake)
        fake = copy.deepcopy(graph)
        external = next(x for x in fake["unresolved_imports"] if x["kind"] == "declared-external")
        external["classification_evidence"]["go_mod"] = "unrelated/go.mod"
        with self.assertRaisesRegex(ValueError, "external evidence"):
            self.gate(fake)
        with self.assertRaisesRegex(ValueError, "schema"):
            self.gate({**graph, "schema_version": 1})
        with self.assertRaisesRegex(ValueError, "scope"):
            self.gate({**graph, "scope": "unknown"})

    def test_external_prefix_segment_is_not_forbidden_scope(self):
        self.write("go.mod", "module example.org/project\nrequire example.org/target_extra v1.0.0\n")
        self.write("target/go.mod", "module example.org/target\n")
        self.write("target/target.go", "package target\n")
        self.write("domain/a.go", 'package domain\nimport _ "example.org/target_extra/pkg"\n')
        graph = analyzer.analyze(self.root)
        result = check(graph, "BOUNDARY", "example.org/project/domain", "example.org/target")
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["out_of_scope_imports"][0]["kind"], "declared-external")

    def test_declared_external_inside_forbidden_scope_stays_incomplete(self):
        self.write("go.mod", "module example.org/project\nrequire example.org/target v1.0.0\n")
        self.write("target/go.mod", "module example.org/target/observed\n")
        self.write("target/target.go", "package target\n")
        self.write("domain/a.go", 'package domain\nimport _ "example.org/target/missing"\n')
        graph = analyzer.analyze(self.root)
        result = check(graph, "BOUNDARY", "example.org/project/domain", "example.org/target")
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["unresolved_in_source"][0]["kind"], "declared-external")

    def test_unsupported_requirement_fails_closed(self):
        self.write("go.mod", 'module example.org/project\nrequire "github.com/example/x" v1.0.0\n')
        with self.assertRaisesRegex(ValueError, "require"):
            analyzer.analyze(self.root)


if __name__ == "__main__":
    unittest.main()
