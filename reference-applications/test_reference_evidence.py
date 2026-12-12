"""Verify real producer output against the trusted synthetic reference apps."""
import json
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
APPS = Path(__file__).resolve().parent


def invoke(*args, expected=0):
    result = subprocess.run([sys.executable, *map(str, args)], capture_output=True,
                            text=True, timeout=30, check=False)
    if result.returncode != expected:
        raise AssertionError((result.returncode, result.stdout, result.stderr))
    return result


class ReferenceEvidenceTest(unittest.TestCase):
    def test_go_production_graph_and_explicit_baseline(self):
        target = APPS / "go"
        analyzer = ROOT / "plugins/dependency-analyzer/analyzer.py"
        graph_run = invoke(analyzer, target)
        self.assertEqual(graph_run.stdout, invoke(analyzer, target).stdout)
        graph = json.loads(graph_run.stdout)
        self.assertEqual(graph["schema_version"], 2)
        self.assertEqual(graph["scope"], "go-production-java-all-lexical-v1")
        self.assertEqual(graph["exclusions"]["go_test_files"], 1)
        self.assertEqual(graph["cycles"], [])
        self.assertEqual({(e["source"], e["target"]) for e in graph["edges"]}, {
            ("go:example.org/aek/reference-go/domain", "go:example.org/aek/reference-go/audit"),
            ("go:example.org/aek/reference-go/storage", "go:example.org/aek/reference-go/domain"),
        })
        self.assertTrue(any(x["import"] == "fmt" and x["kind"] == "stdlib"
                            for x in graph["unresolved_imports"]))
        self.assertFalse(any("quote_test.go" in e["evidence"] for e in graph["edges"]))
        result = invoke(target / "snapshot.py", "--snapshot", "synthetic-reference-v1")
        self.assertEqual(result.stdout, invoke(target / "snapshot.py", "--snapshot", "synthetic-reference-v1").stdout)
        snapshot = json.loads(result.stdout)
        policy = snapshot["policy_result"]
        self.assertEqual(policy["decision"], "violation")
        finding = policy["rules"][0]["findings"][0]
        self.assertEqual(finding["evidence"], ["domain/quote.go"])
        self.assertFalse(finding["suppressed"])
        self.assertTrue(any(x["import"] == "fmt" for x in policy["rules"][0]["out_of_scope_imports"]))
        metrics = snapshot["metrics"]
        domain = next(p for p in metrics["packages"] if p["package"] == "go:example.org/aek/reference-go/domain")
        self.assertEqual((domain["ca"], domain["ce"], domain["instability"]), (1, 1, 0.5))
        self.assertEqual(metrics["provenance"]["uncertain_import_count"], 0)
        self.assertGreater(metrics["provenance"]["unresolved_import_count"], 0)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            snapshot_path, baseline_path = root / "snapshot.json", root / "baseline.json"
            snapshot_path.write_text(result.stdout, encoding="utf-8")
            fitness = ROOT / "harnesses/architecture-fitness/fitness.py"
            config = target / "ratchets.json"
            baseline = invoke(fitness, "baseline", "--snapshot", snapshot_path, "--config", config)
            baseline_path.write_text(baseline.stdout, encoding="utf-8")
            report = json.loads(invoke(fitness, "evaluate", "--baseline", baseline_path,
                                       "--current", snapshot_path, "--config", config,
                                       "--date", "2026-12-12").stdout)
            self.assertEqual(report["decision"], "pass")
            self.assertEqual(report["findings"][0]["status"], "tolerated")
            # An intentionally nonfunctional graph-only mutation demonstrates
            # resolved evidence; it is not a refactoring or a functional test.
            revised = root / "revised"
            shutil.copytree(target, revised)
            source = revised / "domain/quote.go"
            source.write_text("package domain\n", encoding="utf-8")
            spec = importlib.util.spec_from_file_location("reference_snapshot", target / "snapshot.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            module.HERE = revised
            updated = module.snapshot("synthetic-reference-v2")
            self.assertEqual(updated["policy_result"]["decision"], "pass")
            current_path = root / "current.json"
            current_path.write_text(json.dumps(updated), encoding="utf-8")
            report = json.loads(invoke(fitness, "evaluate", "--baseline", baseline_path,
                                       "--current", current_path, "--config", config,
                                       "--date", "2026-12-12").stdout)
            self.assertEqual((report["decision"], report["findings"][0]["status"]), ("pass", "resolved"))

    def test_java_production_graph_and_metrics(self):
        target = APPS / "java/src/main"
        graph = json.loads(invoke(ROOT / "plugins/dependency-analyzer/analyzer.py", target).stdout)
        self.assertEqual(graph["schema_version"], 2)
        self.assertEqual(graph["cycles"], [[
            "java:org.aek.reference.domain", "java:org.aek.reference.infrastructure"]])
        edges = {(e["source"], e["target"]): e["evidence"] for e in graph["edges"]}
        self.assertIn("java/org/aek/reference/domain/QuoteService.java",
                      edges[("java:org.aek.reference.domain", "java:org.aek.reference.infrastructure")])
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "graph.json"
            path.write_text(json.dumps(graph), encoding="utf-8")
            metrics = json.loads(invoke(ROOT / "plugins/architecture-metrics/metrics.py", path,
                                        "--snapshot", "synthetic-reference-v1").stdout)
        domain = next(p for p in metrics["packages"] if p["package"] == "java:org.aek.reference.domain")
        self.assertEqual((domain["ca"], domain["ce"], domain["instability"]), (1, 1, 0.5))
        self.assertIsNone(domain["abstractness"])


if __name__ == "__main__":
    unittest.main()
