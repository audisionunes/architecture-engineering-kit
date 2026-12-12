import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from metrics import measure


ANALYZER = Path(__file__).resolve().parent.parent / "dependency-analyzer" / "analyzer.py"


class MetricsTest(unittest.TestCase):
    def test_real_analyzer_synthetic_java_go(self):
        spec = importlib.util.spec_from_file_location("dependency_analyzer", ANALYZER)
        analyzer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(analyzer)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = {
                "go.mod": "module example.org/test\n",
                "a/a.go": 'package a\nimport "example.org/test/b"\n',
                "b/b.go": 'package b\nimport "example.org/test/a"\n',
                "c/c.go": 'package c\nimport "example.org/test/b"\n',
                "d/d.go": "package d\n",
                "one/A.java": "package one;\nimport two.B;\n",
                "two/B.java": "package two;\n",
                "three/C.java": "package three;\nimport two.B;\nimport external.Unknown;\n",
            }
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            graph = analyzer.analyze(root)
            result = measure(graph, "fixture-v1")
            actual = {item["package"]: item for item in result["packages"]}
            # Manual counts: Go b receives imports from a and c, and imports a.
            self.assertEqual((actual["go:example.org/test/b"]["ca"],
                              actual["go:example.org/test/b"]["ce"],
                              actual["go:example.org/test/b"]["instability"]), (2, 1, 1 / 3))
            self.assertEqual((actual["go:example.org/test/a"]["ca"],
                              actual["go:example.org/test/a"]["ce"],
                              actual["go:example.org/test/a"]["instability"]), (1, 1, 0.5))
            self.assertEqual((actual["java:two"]["ca"], actual["java:two"]["ce"],
                              actual["java:two"]["instability"]), (2, 0, 0.0))
            self.assertEqual((actual["java:one"]["ca"], actual["java:one"]["ce"],
                              actual["java:one"]["instability"]), (0, 1, 1.0))
            self.assertIsNone(actual["go:example.org/test/d"]["instability"])
            self.assertEqual(actual["go:example.org/test/d"]["instability_unavailable_reason"], "zero_coupling")
            self.assertTrue(all(item["abstractness"] is None and item["distance"] is None for item in actual.values()))
            self.assertEqual(result["provenance"]["unresolved_import_count"], 1)
            self.assertEqual(result, measure(graph, "fixture-v1"))
            changed = copy.deepcopy(graph)
            changed["limitations"].append("changed")
            self.assertNotEqual(result["provenance"]["graph_sha256"],
                                measure(changed, "fixture-v1")["provenance"]["graph_sha256"])

    def test_invalid_graph_and_version(self):
        graph = {"schema_version": 2, "scope": "go-production-java-all-lexical-v1", "exclusions": {"go_test_files": 0}, "go_stdlib_inventory": {"version": "go1.23.12", "source_commit": "dd8b7ad9268c2fbde675132a41b4e4da02eef94d"}, "go_modules": [], "nodes": ["java:a", "java:b"], "edges": [],
                 "unresolved_imports": [], "limitations": [], "cycles": []}
        for invalid in (None, {}, {**graph, "schema_version": 1}, {**graph, "schema_version": True},
                        {**graph, "nodes": ["java:a", "java:a"]},
                        {**graph, "edges": [{"source": "java:a", "target": "java:missing",
                                               "kind": "static-import", "evidence": ["x"]}]}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                measure(invalid, "v1")

    def test_high_coupling_and_duplicate_edges(self):
        nodes = ["go:hub"] + [f"go:p{i}" for i in range(12)]
        edges = [{"source": n, "target": "go:hub", "kind": "static-import", "evidence": ["p.go"]}
                 for n in nodes[1:]]
        graph = {"schema_version": 2, "scope": "go-production-java-all-lexical-v1", "exclusions": {"go_test_files": 0}, "go_stdlib_inventory": {"version": "go1.23.12", "source_commit": "dd8b7ad9268c2fbde675132a41b4e4da02eef94d"}, "go_modules": [], "nodes": nodes, "edges": edges,
                 "unresolved_imports": [], "limitations": [], "cycles": []}
        hub = next(x for x in measure(graph, "v1")["packages"] if x["package"] == "go:hub")
        self.assertEqual((hub["ca"], hub["ce"], hub["instability"]), (12, 0, 0.0))
        with self.assertRaisesRegex(ValueError, "duplicate edge"):
            measure({**graph, "edges": edges + edges[:1]}, "v1")

    def test_cli_malformed_json_emits_no_partial_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            graph = Path(tmp) / "graph.json"
            graph.write_text("{", encoding="utf-8")
            command = [sys.executable, str(Path(__file__).with_name("metrics.py")), str(graph), "--snapshot", "v1"]
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
