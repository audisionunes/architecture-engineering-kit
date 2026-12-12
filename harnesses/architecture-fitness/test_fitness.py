import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from fitness import compare, digest

ROOT = Path(__file__).resolve().parents[2]
ANALYZER = ROOT / "plugins/dependency-analyzer/analyzer.py"
METRICS = ROOT / "plugins/architecture-metrics/metrics.py"
POLICY = ROOT / "harnesses/architecture-policy/engine.py"
FITNESS = Path(__file__).with_name("fitness.py")
DATE = "2026-12-12"
TOOLS = {"analyzer": "analyzer-v1", "metrics": "metrics-v1",
         "policy": "policy-v1", "java": "archunit-reference-v1"}
RULES = {"schema_version": 1, "rules": [{
    "id": "BOUNDARY", "kind": "go-import-boundary", "language": "go",
    "source": "example.org/fixture/domain", "forbidden": "example.org/fixture/infra",
}], "exceptions": []}
CONFIG = {"schema_version": 1, "scope": "synthetic-go", "metrics": [], "exceptions": [], "java_checks": []}


def run(args, expected=0):
    result = subprocess.run([sys.executable, *map(str, args)], text=True, capture_output=True, timeout=30)
    if result.returncode != expected:
        raise AssertionError((result.returncode, result.stdout, result.stderr))
    return result


def make_snapshot(root, revision, files=1, extra=False, unresolved=False, java=None):
    source = root / revision
    (source / "domain").mkdir(parents=True)
    (source / "infra").mkdir()
    (source / "go.mod").write_text("module example.org/fixture\n\ngo 1.20\n")
    (source / "infra/store.go").write_text("package infra\n")
    (source / "domain/order.go").write_text(
        'package domain\n' + ('import _ "example.org/fixture/infra"\n' if files else "") +
        ('import _ "example.org/missing"\n' if unresolved else ""))
    if files > 1:
        (source / "domain/second.go").write_text('package domain\nimport _ "example.org/fixture/infra"\n')
    if extra:
        (source / "domain/sub").mkdir()
        (source / "domain/sub/other.go").write_text('package sub\nimport _ "example.org/fixture/infra"\n')
    graph = run([ANALYZER, source]).stdout
    graph_path, policy_path = root / (revision + "-graph.json"), root / (revision + "-policy.json")
    graph_path.write_text(graph, encoding="utf-8")
    policy_path.write_text(json.dumps(RULES), encoding="utf-8")
    metrics = json.loads(run([METRICS, graph_path, "--snapshot", revision]).stdout)
    result = json.loads(run([POLICY, "--graph", graph_path, "--policy", policy_path, "--date", DATE],
                            2 if unresolved else 1 if files or extra else 0).stdout)
    return {"schema_version": 1, "snapshot": revision, "scope": "synthetic-go",
            "tools": copy.deepcopy(TOOLS), "policy": copy.deepcopy(RULES), "policy_result": result, "metrics": metrics,
            "java": java or {}}


def baseline(snapshot, config):
    return {"schema_version": 1, "snapshot": snapshot, "snapshot_sha256": digest(snapshot),
            "ratchets_sha256": digest({k: v for k, v in config.items() if k != "exceptions"})}


class FitnessTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.old = make_snapshot(self.root, "old")
        self.config = copy.deepcopy(CONFIG)

    def evaluate(self, current):
        return compare(baseline(self.old, self.config), current, self.config, DATE)

    def test_existing_debt_is_tolerated_and_resolved(self):
        unchanged = make_snapshot(self.root, "unchanged")
        report = self.evaluate(unchanged)
        self.assertEqual((report["decision"], report["findings"][0]["status"]), ("pass", "tolerated"))
        resolved = self.evaluate(make_snapshot(self.root, "resolved", files=0))
        self.assertEqual((resolved["decision"], resolved["findings"][0]["status"]), ("pass", "resolved"))

    def test_new_and_worsening_block(self):
        worsening = self.evaluate(make_snapshot(self.root, "worse", files=2))
        self.assertEqual((worsening["decision"], worsening["findings"][0]["status"]), ("violation", "worsened"))
        new = self.evaluate(make_snapshot(self.root, "new", extra=True))
        self.assertEqual(new["decision"], "violation")
        self.assertEqual([x["status"] for x in new["findings"]], ["tolerated", "new"])
        self.assertIn("go:example.org/fixture/domain/sub", new["packages"]["new"])

    def test_exception_exact_expiry_and_coverage(self):
        current = make_snapshot(self.root, "worse", files=2)
        self.config["exceptions"] = [{"id": "EX1", "identity": current["policy_result"]["rules"][0]["findings"][0]["identity"],
             "max_evidence_files": 2, "expires": DATE, "owner": "team", "approval": "review", "rationale": "migration"}]
        self.assertEqual(self.evaluate(current)["decision"], "pass")
        self.config["exceptions"][0]["max_evidence_files"] = 1
        self.assertEqual(self.evaluate(current)["decision"], "violation")
        self.config["exceptions"][0]["max_evidence_files"] = 2
        self.config["exceptions"][0]["expires"] = "2026-12-11"
        report = self.evaluate(current)
        self.assertEqual((report["decision"], report["ratchet_exceptions"][0]["status"]), ("violation", "expired"))
        unknown = make_snapshot(self.root, "unknown-exception", files=2, unresolved=True)
        self.config["exceptions"][0]["expires"] = DATE
        self.assertEqual(self.evaluate(unknown)["decision"], "incomplete")

    def test_duplicate_finding_and_ambiguous_configuration_rejected(self):
        current = make_snapshot(self.root, "duplicate")
        findings = current["policy_result"]["rules"][0]["findings"]
        findings.append(copy.deepcopy(findings[0]))
        with self.assertRaisesRegex(ValueError, "duplicate finding"):
            self.evaluate(current)
        self.config["metrics"] = [{"package": "go:a", "metric": "ce", "direction": "non_increasing"}] * 2
        with self.assertRaisesRegex(ValueError, "duplicate metric"):
            self.evaluate(make_snapshot(self.root, "duplicate-config"))

    def test_upstream_exception_does_not_authorize_worsening(self):
        current = make_snapshot(self.root, "suppressed", files=2)
        ident = current["policy_result"]["rules"][0]["findings"][0]["identity"]
        current["policy"]["exceptions"] = [{"id": "POLICY-EX", **ident,
            "rationale": "migration", "owner": "team", "approval": "review", "expires": DATE}]
        policy_file = self.root / "suppressed-policy-with-exception.json"
        policy_file.write_text(json.dumps(current["policy"]))
        current["policy_result"] = json.loads(run([
            POLICY, "--graph", self.root / "suppressed-graph.json", "--policy", policy_file,
            "--date", DATE]).stdout)
        self.assertTrue(current["policy_result"]["rules"][0]["findings"][0]["suppressed"])
        report = self.evaluate(current)
        self.assertEqual(report["decision"], "violation")
        self.assertEqual(report["policy_exceptions"]["current"][0]["status"], "applied")

    def test_ratchet_configuration_cannot_be_relaxed(self):
        original = baseline(self.old, self.config)
        self.config["metrics"] = [{"package": "go:example.org/fixture/domain", "metric": "ce", "direction": "non_increasing"}]
        with self.assertRaisesRegex(ValueError, "changed ratchet"):
            compare(original, make_snapshot(self.root, "new-config"), self.config, DATE)

    def test_incomplete_evidence_and_compatibility(self):
        current = make_snapshot(self.root, "unknown", unresolved=True)
        self.assertEqual(self.evaluate(current)["decision"], "incomplete")
        current = make_snapshot(self.root, "valid")
        current["scope"] = "different"
        with self.assertRaisesRegex(ValueError, "scope"):
            self.evaluate(current)
        current["scope"] = "synthetic-go"
        current["tools"] = {**TOOLS, "metrics": "different"}
        with self.assertRaisesRegex(ValueError, "versions"):
            self.evaluate(current)
        current = make_snapshot(self.root, "bad-schema")
        current["metrics"]["schema_version"] = 2
        with self.assertRaisesRegex(ValueError, "schema"):
            self.evaluate(current)
        current = make_snapshot(self.root, "changed-policy")
        current["policy"]["rules"][0]["source"] = "example.org/fixture"
        current["policy_result"]["provenance"]["policy_sha256"] = digest(current["policy"])
        with self.assertRaisesRegex(ValueError, "semantics"):
            self.evaluate(current)

    def test_metric_ratchets_missing_values_and_package_changes(self):
        self.config["metrics"] = [{"package": "go:example.org/fixture/domain", "metric": "ce", "direction": "non_increasing"}]
        current = make_snapshot(self.root, "stable")
        self.assertEqual(self.evaluate(current)["metrics"][0]["status"], "pass")
        self.config["metrics"][0]["metric"] = "abstractness"
        self.assertEqual(self.evaluate(current)["decision"], "incomplete")

    def test_metric_regression_is_not_a_score(self):
        self.config["metrics"] = [{"package": "go:example.org/fixture/infra", "metric": "ca", "direction": "non_increasing"}]
        current = make_snapshot(self.root, "metric-worse", extra=True)
        result = self.evaluate(current)
        self.assertEqual(result["metrics"][0]["status"], "violation")
        self.assertEqual((result["metrics"][0]["baseline"], result["metrics"][0]["current"]), (1, 2))
        self.config["metrics"][0]["package"] = "go:missing"
        self.assertEqual(self.evaluate(current)["decision"], "incomplete")

    def test_java_status_missing_and_failed_block(self):
        self.config["java_checks"] = ["reference"]
        current = make_snapshot(self.root, "java")
        evidence = lambda rev, status: {"status": status, "scope": "synthetic-go", "snapshot": rev, "sha256": "a" * 64}
        self.old["java"] = {"reference": evidence("old", "pass")}
        self.assertEqual(self.evaluate(current)["decision"], "incomplete")
        current["java"] = {"reference": evidence("java", "violation")}
        self.assertEqual(self.evaluate(current)["decision"], "violation")
        current["java"]["reference"]["status"] = "pass"
        self.assertEqual(self.evaluate(current)["decision"], "pass")

    def test_cli_deterministic_duplicate_keys_and_no_baseline_mutation(self):
        current = make_snapshot(self.root, "current")
        snapshot_file, config_file = self.root / "snapshot.json", self.root / "config.json"
        baseline_file, current_file = self.root / "baseline.json", self.root / "current.json"
        snapshot_file.write_text(json.dumps(self.old))
        config_file.write_text(json.dumps(self.config))
        captured = run([FITNESS, "baseline", "--snapshot", snapshot_file, "--config", config_file])
        baseline_file.write_text(captured.stdout)
        current_file.write_text(json.dumps(current))
        before = hashlib.sha256(baseline_file.read_bytes()).hexdigest()
        args = [FITNESS, "evaluate", "--baseline", baseline_file, "--current", current_file,
                "--config", config_file, "--date", DATE]
        self.assertEqual(run(args).stdout, run(args).stdout)
        self.assertEqual(before, hashlib.sha256(baseline_file.read_bytes()).hexdigest())
        config_file.write_text('{"schema_version": 1, "schema_version": 1}')
        bad = run(args, 2)
        self.assertEqual(bad.stdout, "")
        self.assertIn("duplicate", bad.stderr)


if __name__ == "__main__":
    unittest.main()
