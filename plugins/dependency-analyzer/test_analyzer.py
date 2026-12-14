import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import analyzer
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

    def test_java25_unsupported_forms_fail_without_partial_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "Sample.java"
            for content, reason in (
                ("package demo; import module java.base; class Sample {}", "unsupported Java import syntax"),
                ('void main() { System.out.println("example"); }', "missing or unsupported Java package"),
            ):
                source.write_text(content, encoding="utf-8")
                stdout, stderr = StringIO(), StringIO()
                with self.subTest(content=content), patch("sys.argv", ["analyzer", str(root)]):
                    with redirect_stdout(stdout), redirect_stderr(stderr):
                        self.assertEqual(analyzer.main(), 2)
                    self.assertEqual(stdout.getvalue(), "")
                    self.assertIn(reason, stderr.getvalue())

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

    def test_literals_do_not_create_packages_or_imports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = {
                "go.mod": "module example.org/test\n",
                "a/a.go": 'package a\nconst s = `\nimport "example.org/test/b"\n`\n',
                "b/b.go": 'package b\nconst s = "import \\"example.org/test/a\\""\n',
                "java/A.java": 'package one;\nclass A { String s = "import two.B;"; char c = \'x\';\nString t = """\npackage fake;\nimport two.B;\n"""; }\n',
                "java/B.java": "package two;\nclass B {}\n",
            }
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            result = analyze(root)
            self.assertEqual(result["edges"], [])
            self.assertNotIn("java:fake", result["nodes"])
            (root / "java/A.java").write_text('class A { String s = "package fake;"; }', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "package"):
                analyze(root)

    def test_real_go_import_survives_raw_string_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "go.mod").write_text("module example.org/test\n", encoding="utf-8")
            for folder in ("a", "b"):
                (root / folder).mkdir()
            (root / "a/a.go").write_text(
                'package a\nimport "example.org/test/b"\n'
                'const sample = `\nimport (\n "example.org/test/ghost"\n)\n`\n',
                encoding="utf-8",
            )
            (root / "b/b.go").write_text("package b\n", encoding="utf-8")
            result = analyze(root)
            self.assertEqual([(e["source"], e["target"]) for e in result["edges"]],
                             [("go:example.org/test/a", "go:example.org/test/b")])
            self.assertEqual(result["unresolved_imports"], [])

    def test_discovery_limits_fail_without_partial_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i in range(4):
                (root / f"unrelated{i}.txt").write_text("x", encoding="utf-8")
            for i in range(3):
                (root / f"dir{i}").mkdir()
            for setting, limit, message in (
                ("MAX_ENTRIES", 3, "filesystem entry limit"),
                ("MAX_DIRECTORIES", 2, "directory limit"),
            ):
                stdout, stderr = StringIO(), StringIO()
                with patch.object(analyzer, setting, limit), patch("sys.argv", ["analyzer", str(root)]):
                    with redirect_stdout(stdout), redirect_stderr(stderr):
                        result = analyzer.main()
                self.assertEqual(result, 2)
                self.assertEqual(stdout.getvalue(), "")
                self.assertIn(message, stderr.getvalue())


if __name__ == "__main__":
    unittest.main()

