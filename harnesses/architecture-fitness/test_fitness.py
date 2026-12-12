import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from fitness import capture_baseline, compare, digest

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


def make_snapshot(root, revision, files=1, extra=False, unresolved=False, java=None,
                  known_imports=False, unknown_outside=False):
    source = root / revision
    (source / "domain").mkdir(parents=True)
    (source / "infra").mkdir()
    (source / "go.mod").write_text("module example.org/fixture\n\ngo 1.20\n" +
                                   ("require example.org/external v1.0.0\n" if known_imports else ""))
    (source / "infra/store.go").write_text("package infra\n" +
                                           ('import _ "unknown.example/thing"\n' if unknown_outside else ""))
    (source / "domain/order.go").write_text(
        'package domain\n' + ('import _ "example.org/fixture/infra"\n' if files else "") +
        ('import _ "example.org/missing"\n' if unresolved else "") +
        ('import "fmt"\nimport _ "example.org/external/pkg"\n' if known_imports else ""))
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


def evaluate_policy(root, snapshot, config, date, expected):
    path = root / (snapshot["snapshot"] + "-custom-policy.json")
    path.write_text(json.dumps(config), encoding="utf-8")
    snapshot["policy"] = copy.deepcopy(config)
    snapshot["policy_result"] = json.loads(run([
        POLICY, "--graph", root / (snapshot["snapshot"] + "-graph.json"),
        "--policy", path, "--date", date], expected).stdout)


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
        current["metrics"]["schema_version"] = 1
        with self.assertRaisesRegex(ValueError, "schema"):
            self.evaluate(current)
        current = make_snapshot(self.root, "bad-graph-schema")
        current["policy_result"]["provenance"]["graph_schema_version"] = 1
        with self.assertRaisesRegex(ValueError, "provenance"):
            self.evaluate(current)
        current = make_snapshot(self.root, "bad-scope")
        current["metrics"]["provenance"]["scope"] = "old-test-inclusive"
        with self.assertRaisesRegex(ValueError, "provenance"):
            self.evaluate(current)
        current = make_snapshot(self.root, "bad-count")
        del current["metrics"]["provenance"]["uncertain_import_count"]
        with self.assertRaisesRegex(ValueError, "uncertain"):
            self.evaluate(current)
        for invalid in (True, -1, 1):
            current["metrics"]["provenance"]["uncertain_import_count"] = invalid
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "uncertain"):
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

    def test_real_known_imports_do_not_block_metrics_but_uncertain_imports_do(self):
        self.config["metrics"] = [{"package": "go:example.org/fixture/domain", "metric": "ce", "direction": "non_increasing"}]
        self.old = make_snapshot(self.root, "known-old", known_imports=True)
        current = make_snapshot(self.root, "known-current", known_imports=True)
        prov = current["metrics"]["provenance"]
        self.assertEqual((prov["unresolved_import_count"], prov["uncertain_import_count"]), (2, 0))
        self.assertEqual(len(current["policy_result"]["rules"][0]["out_of_scope_imports"]), 2)
        self.assertEqual(capture_baseline(self.old, self.config)["snapshot_sha256"], digest(self.old))
        self.assertEqual(self.evaluate(current)["decision"], "pass")
        current = make_snapshot(self.root, "unknown-outside", known_imports=True, unknown_outside=True)
        self.assertNotEqual(current["policy_result"]["decision"], "incomplete")
        self.assertEqual(current["metrics"]["provenance"]["uncertain_import_count"], 1)
        self.assertEqual(self.evaluate(current)["decision"], "incomplete")

    def test_expired_or_revoked_baseline_waiver_requires_separate_authorization(self):
        ident = self.old["policy_result"]["rules"][0]["findings"][0]["identity"]
        waiver = {"id": "TEMP", **ident, "rationale": "temporary", "owner": "team",
                  "approval": "review", "expires": "2026-12-11"}
        policy = {**copy.deepcopy(RULES), "exceptions": [waiver]}
        evaluate_policy(self.root, self.old, policy, "2026-12-10", 0)
        current = make_snapshot(self.root, "expired")
        evaluate_policy(self.root, current, policy, DATE, 1)
        self.assertEqual(current["policy_result"]["exceptions"][0]["status"], "expired")
        snapshot_path, config_path = self.root / "capture.json", self.root / "ratchets.json"
        baseline_path, current_path = self.root / "baseline.json", self.root / "current.json"
        snapshot_path.write_text(json.dumps(self.old), encoding="utf-8")
        config_path.write_text(json.dumps(self.config), encoding="utf-8")
        baseline_path.write_text(run([FITNESS, "baseline", "--snapshot", snapshot_path,
                                      "--config", config_path]).stdout, encoding="utf-8")
        current_path.write_text(json.dumps(current), encoding="utf-8")
        command = [FITNESS, "evaluate", "--baseline", baseline_path, "--current", current_path,
                   "--config", config_path, "--date", DATE]
        report = json.loads(run(command, 1).stdout)
        self.assertEqual(report["findings"][0]["status"], "authorization_lost")
        self.assertTrue(report["findings"][0]["baseline_finding"]["suppressed"])
        self.assertFalse(report["findings"][0]["current_finding"]["suppressed"])
        # Revocation is a distinct policy change with the same unchanged finding.
        evaluate_policy(self.root, current, RULES, DATE, 1)
        current_path.write_text(json.dumps(current), encoding="utf-8")
        self.assertEqual(json.loads(run(command, 1).stdout)["findings"][0]["status"], "authorization_lost")
        self.config["exceptions"] = [{"id": "LEGACY", "identity": ident, "max_evidence_files": 1,
            "expires": DATE, "owner": "team", "approval": "independent-review", "rationale": "approved legacy"}]
        config_path.write_text(json.dumps(self.config), encoding="utf-8")
        report = json.loads(run(command, 0).stdout)
        self.assertEqual(report["ratchet_exceptions"][0]["status"], "applied")
        self.assertEqual(report["findings"][0]["exception_id"], "LEGACY")
        self.config["exceptions"][0]["expires"] = "2026-12-11"
        config_path.write_text(json.dumps(self.config), encoding="utf-8")
        self.assertEqual(json.loads(run(command, 1).stdout)["ratchet_exceptions"][0]["status"], "expired")

    def test_still_active_baseline_waiver_stays_temporary(self):
        ident = self.old["policy_result"]["rules"][0]["findings"][0]["identity"]
        waiver = {"id": "TEMP", **ident, "rationale": "temporary", "owner": "team",
                  "approval": "review", "expires": "2026-12-31"}
        policy = {**copy.deepcopy(RULES), "exceptions": [waiver]}
        evaluate_policy(self.root, self.old, policy, "2026-12-10", 0)
        current = make_snapshot(self.root, "still-suppressed")
        evaluate_policy(self.root, current, policy, DATE, 0)
        report = self.evaluate(current)
        self.assertEqual((report["decision"], report["findings"][0]["status"]), ("pass", "tolerated"))
        self.assertEqual(report["policy_exceptions"]["current"][0]["status"], "applied")

    def test_baseline_capture_rejects_missing_required_evidence(self):
        snapshot_path, config_path = self.root / "capture.json", self.root / "ratchets.json"
        command = [FITNESS, "baseline", "--snapshot", snapshot_path, "--config", config_path]
        for metric in ("abstractness", "distance"):
            self.config["metrics"] = [{"package": "go:example.org/fixture/domain", "metric": metric,
                                       "direction": "non_increasing"}]
            snapshot_path.write_text(json.dumps(self.old), encoding="utf-8")
            config_path.write_text(json.dumps(self.config), encoding="utf-8")
            self.assertEqual(run(command, 2).stdout, "")
        self.config["metrics"][0]["package"] = "go:missing"
        config_path.write_text(json.dumps(self.config), encoding="utf-8")
        self.assertEqual(run(command, 2).stdout, "")
        self.config["metrics"] = []
        self.config["java_checks"] = ["reference"]
        for value in (None, {"status": "incomplete", "snapshot": "old", "scope": "synthetic-go", "sha256": "a" * 64},
                      {"status": "violation", "snapshot": "old", "scope": "synthetic-go", "sha256": "a" * 64},
                      {"status": "pass", "snapshot": "other", "scope": "synthetic-go", "sha256": "a" * 64}):
            snapshot = copy.deepcopy(self.old)
            snapshot["java"] = {} if value is None else {"reference": value}
            snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
            config_path.write_text(json.dumps(self.config), encoding="utf-8")
            self.assertEqual(run(command, 2).stdout, "")
        snapshot["java"]["reference"]["snapshot"] = "old"
        snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
        self.assertEqual(run(command, 0).returncode, 0)
        unknown = make_snapshot(self.root, "unknown-baseline", unknown_outside=True)
        self.config["java_checks"] = []
        self.config["metrics"] = [{"package": "go:example.org/fixture/domain", "metric": "ce", "direction": "non_increasing"}]
        snapshot_path.write_text(json.dumps(unknown), encoding="utf-8")
        config_path.write_text(json.dumps(self.config), encoding="utf-8")
        self.assertEqual(run(command, 2).stdout, "")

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
