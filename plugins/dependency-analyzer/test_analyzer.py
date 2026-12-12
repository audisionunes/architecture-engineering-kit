import tempfile
import unittest
from pathlib import Path
from analyzer import analyze, cycles


class AnalyzerTest(unittest.TestCase):
    def test_graphs_are_deterministic_and_ignore_comments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = {
                "go.mod": "module example.org/demo\n",
                "a/a.go": 'package a\nimport "example.org/demo/b"\n',
                "b/b.go": 'package b\nimport "example.org/demo/a"\n',
                "src/A.java": "package one;\nimport two.B;\n// import fake.X;\nclass A {}\n",
                "src/B.java": "package two;\nimport one.A;\nclass B {}\n",
            }
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            before = {name: (root / name).read_bytes() for name in files}
            result = analyze(root)
            self.assertEqual(result, analyze(root))
            self.assertEqual(result["cycles"], [["go:example.org/demo/a", "go:example.org/demo/b"],
                                                ["java:one", "java:two"]])
            self.assertEqual(len(result["edges"]), 4)
            self.assertEqual(result["unresolved_imports"], [])
            self.assertEqual(before, {name: (root / name).read_bytes() for name in files})

    def test_cycle_graph_cross_edge(self):
        edges = {("a", "b"), ("a", "c"), ("b", "c")}
        self.assertEqual(cycles({"a", "b", "c"}, edges), [])

    def test_large_graph(self):
        nodes = {str(i) for i in range(3000)}
        edges = {(str(i), str(i + 1)) for i in range(2999)}
        self.assertEqual(cycles(nodes, edges), [])

    def test_multiple_modules_and_unresolved_imports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = {
                "first/go.mod": "module example.org/first\n",
                "first/a/a.go": 'package a\nimport (\n alias "example.org/second/b"\n "fmt"\n)\n',
                "second/go.mod": "module example.org/second\n",
                "second/b/b.go": "package b\n",
                "java/p/A.java": "package p;\nimport missing.External;\nimport static p.A.foo;\n",
            }
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            result = analyze(root)
            self.assertEqual([(e["source"], e["target"]) for e in result["edges"]],
                             [("go:example.org/first/a", "go:example.org/second/b")])
            self.assertEqual({x["import"] for x in result["unresolved_imports"]},
                             {"fmt", "missing.External", "p.A.foo"})
            self.assertEqual(result["cycles"], [])

    def test_malformed_and_oversized_files_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "bad.java"
            path.write_text("not java", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "package"):
                analyze(root)
            path.write_bytes(b"x" * (2 * 1024 * 1024 + 1))
            with self.assertRaisesRegex(ValueError, "oversized"):
                analyze(root)

    def test_invalid_import_and_encoding_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "go.mod").write_text("module example.org/test\n", encoding="utf-8")
            source = root / "main.go"
            source.write_text('package main\nimport (\n broken\n)\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "import"):
                analyze(root)
            source.write_bytes(b"\xff")
            with self.assertRaises(UnicodeDecodeError):
                analyze(root)

    def test_large_source_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i in range(1000):
                path = root / f"p{i}" / "A.java"
                path.parent.mkdir()
                path.write_text(f"package p{i};\nclass A {{}}\n", encoding="utf-8")
            result = analyze(root)
            self.assertEqual(len(result["nodes"]), 1000)
            self.assertEqual(result["edges"], [])

    def test_symlinked_source_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as external:
            root = Path(tmp)
            outside = Path(external) / "secret.java"
            outside.write_text("package forbidden;", encoding="utf-8")
            try:
                (root / "link.java").symlink_to(outside)
            except OSError:
                self.skipTest("symlink creation unavailable")
            self.assertEqual(analyze(root)["nodes"], [])


if __name__ == "__main__":
    unittest.main()

