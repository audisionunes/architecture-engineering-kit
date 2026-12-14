import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evaluate
import export

HASH = "sha256:" + "a" * 64
OTHER = "sha256:" + "b" * 64


def seal(data):
    protocol = data["protocol"]
    frozen = {k: v for k, v in protocol.items() if k != "identity"}
    raw = json.dumps(frozen, sort_keys=True, separators=(",", ":")).encode()
    protocol["identity"] = "sha256:" + hashlib.sha256(raw).hexdigest()
    return data


def sample():
    case = {"id": "go", "language": "go", "truth": ["boundary"], "acceptance_identity": HASH,
            "inputs": {"baseline": HASH, "skill-assisted": OTHER}}
    check = {"status": "unavailable", "acceptance_identity": HASH, "evidence": "not run"}
    run = {"id": "r1", "case_id": "go", "condition": "baseline", "repeat": 0,
           "status": "valid", "reason": "synthetic recorded example",
           "metadata": {"model": "synthetic", "tools": "none", "settings": "fixed",
                        "permissions": "read only", "revision": "synthetic", "input_identity": HASH,
                        "artifact_identity": HASH},
           "claims": [{"id": "c1", "text": "Boundary issue", "evidence": "reviewed source"}],
           "checks": {"functional": copy.deepcopy(check), "architecture": copy.deepcopy(check)},
           "observations": {key: "unavailable" for key in ("time", "tokens", "interventions", "correctness", "regressions")}}
    decision = {"run_id": "r1", "claim_id": "c1", "verdict": "match", "truth_id": "boundary",
                "rationale": "Reviewer inspected an alternative valid source reference.", "reviewer": "synthetic reviewer"}
    return seal({"schema_version": 1, "protocol": {"id": "synthetic", "identity": HASH,
            "cases": [case], "repeats": 2}, "runs": [run], "adjudications": [decision]})


class EvaluationTests(unittest.TestCase):
    def test_adjudicated_matching_duplicate_false_and_unknown(self):
        data = sample()
        run = data["runs"][0]
        run["claims"] += [{"id": "c2", "text": "same issue", "evidence": "alternative source"},
                          {"id": "c3", "text": "false issue", "evidence": "reviewed"},
                          {"id": "c4", "text": "unsupported", "evidence": "unavailable"}]
        for cid, verdict, truth in (("c2", "match", "boundary"), ("c3", "false", None)):
            data["adjudications"].append({"run_id": "r1", "claim_id": cid, "verdict": verdict,
                                          "truth_id": truth, "rationale": "Independent review.", "reviewer": "reviewer"})
        result = evaluate.evaluate(data)
        result_run = result["runs"][0]
        self.assertEqual((result_run["tp"], result_run["fp"], result_run["fn"], result_run["unknown"]), (1, 2, 0, 1))
        self.assertEqual(len(result["missing"]), 3)
        self.assertEqual(result_run["precision"], 1 / 3)
        data["adjudications"][0]["truth_id"] = "not-in-truth"
        with self.assertRaises(ValueError):
            evaluate.evaluate(data)

    def test_missing_predictions_and_empty_truth(self):
        data = sample()
        data["runs"][0]["claims"] = []
        data["adjudications"] = []
        result = evaluate.evaluate(data)["runs"][0]
        self.assertEqual((result["tp"], result["fp"], result["fn"], result["precision"], result["recall"]),
                         (0, 0, 1, None, 0))
        data["protocol"]["cases"][0]["truth"] = []
        seal(data)
        result = evaluate.evaluate(data)["runs"][0]
        self.assertIsNone(result["precision"])
        self.assertIsNone(result["recall"])

    def test_invalid_excluded_and_incomparable_runs(self):
        data = sample()
        for i, status in enumerate(("valid", "invalid", "excluded"), 2):
            run = copy.deepcopy(data["runs"][0])
            run.update(id="r" + str(i), condition="skill-assisted" if i != 3 else "baseline", repeat=1,
                       status=status, reason="synthetic " + status)
            if i == 4:
                run["repeat"] = 0
            run["metadata"]["input_identity"] = OTHER if run["condition"] == "skill-assisted" else HASH
            run["claims"] = []
            if i == 4:
                run["metadata"]["model"] = "different model"
            data["runs"].append(run)
        result = evaluate.evaluate(data)
        self.assertEqual(len(result["aggregates"]), 3)
        self.assertIsNone(next(r for r in result["runs"] if r["id"] == "r3")["tp"])
        self.assertEqual(result["missing"], [])
        data["runs"][0]["checks"]["functional"]["acceptance_identity"] = OTHER
        with self.assertRaisesRegex(ValueError, "acceptance"):
            evaluate.evaluate(data)

    def test_variance_reproducibility_and_input_mismatch(self):
        data = sample()
        second = copy.deepcopy(data["runs"][0])
        second.update(id="r2", repeat=1, claims=[])
        data["runs"].append(second)
        a = evaluate.evaluate(data)
        self.assertEqual(a, evaluate.evaluate(copy.deepcopy(data)))
        self.assertEqual(a["aggregates"][0]["recall_range"], [0, 1])
        self.assertEqual(a["aggregates"][0]["recall_variance"], 0.5)
        second["metadata"]["input_identity"] = OTHER
        with self.assertRaisesRegex(ValueError, "metadata"):
            evaluate.evaluate(data)

    def test_cli_fails_closed_duplicate_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "in.json"
            path.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
            result = subprocess.run([sys.executable, str(HERE / "evaluate.py"), "--input", str(path)],
                                    capture_output=True, text=True, timeout=20)
            self.assertEqual((result.returncode, result.stdout), (2, ""))

    def test_allowlisted_exports_both_conditions(self):
        with tempfile.TemporaryDirectory() as temp:
            for case in ("java", "go", "go-alt"):
                for condition in ("baseline", "skill-assisted"):
                    root = Path(temp) / (case + condition)
                    manifest = export.export(case, condition, root)
                    paths = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
                    self.assertEqual(paths, set(manifest["files"]) | {"manifest.json"})
                    self.assertEqual("guidance/SKILL.md" in paths, condition == "skill-assisted")
                    self.assertTrue(all("reviewer" not in p and "test" not in p.lower() and "evaluation" not in p for p in paths))
                    self.assertTrue(all("good" not in p and "bad" not in p for p in paths))
                    for path, identity in manifest["files"].items():
                        self.assertEqual(identity, "sha256:" + hashlib.sha256((root / path).read_bytes()).hexdigest())
                        if case == "go-alt":
                            self.assertNotIn(b"example.org/good", (root / path).read_bytes())
                    with self.assertRaises(FileExistsError):
                        export.export(case, condition, root)

    def test_manifest_source_tamper_fails_before_export(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "sample"
            source.write_text("different", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                export.read_checked(source, "0" * 64)
        with self.assertRaisesRegex(ValueError, "outside the repository"):
            export.export("go", "baseline", export.ROOT / "should-not-be-created")

    def test_symbolic_link_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source"
            source.write_bytes(b"data")
            link = root / "link"
            try:
                link.symlink_to(source)
            except (OSError, NotImplementedError):
                self.skipTest("symbolic link creation is not available")
            with self.assertRaisesRegex(ValueError, "symbolic links"):
                export.read_checked(link, hashlib.sha256(b"data").hexdigest())

    def test_synthetic_example_and_protocol_manifest_identities(self):
        example = json.loads((HERE / "reviewer/synthetic-example.json").read_text(encoding="utf-8"))
        report = evaluate.evaluate(example)
        self.assertEqual(len(report["runs"]), 6)
        self.assertTrue(all(run["checks"]["functional"]["status"] == "unavailable" for run in report["runs"]))
        acceptance = "sha256:" + hashlib.sha256((HERE / "reviewer/acceptance.json").read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as temp:
            for case in example["protocol"]["cases"]:
                self.assertEqual(case["acceptance_identity"], acceptance)
                for condition in ("baseline", "skill-assisted"):
                    manifest = export.export(case["id"], condition, Path(temp) / (case["id"] + condition))
                    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
                    self.assertEqual(case["inputs"][condition], "sha256:" + hashlib.sha256(raw).hexdigest())
        example["protocol"]["id"] = "changed without updating the hash"
        with self.assertRaisesRegex(ValueError, "protocol identity mismatch"):
            evaluate.evaluate(example)

    def test_frozen_acceptance_and_fixture_labels_against_existing_analyzer(self):
        root = HERE.parents[1]
        reviewer = HERE / "reviewer"
        cases = json.loads((reviewer / "cases.json").read_text(encoding="utf-8"))
        frozen = json.loads((reviewer / "acceptance.json").read_text(encoding="utf-8"))
        self.assertEqual(set(frozen), {p for case in cases.values() for p in case["acceptance"]})
        for path, digest in frozen.items():
            self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), digest)
        inputs = {"java": "reference-applications/java/src/main", "go": "reference-applications/go",
                  "go-alt": "harnesses/go-architecture/fixtures/good"}
        for case, scope in inputs.items():
            process = subprocess.run([sys.executable, str(root / "plugins/dependency-analyzer/analyzer.py"),
                                      str(root / scope)], capture_output=True, text=True, timeout=20)
            self.assertEqual(process.returncode, 0, process.stderr)
            graph = json.loads(process.stdout)
            matches = [edge for edge in graph["edges"] if edge["source"].endswith((".domain", "/domain"))
                       and edge["target"].endswith((".infrastructure", "/audit", "/infrastructure"))]
            self.assertEqual(bool(matches), bool(cases[case]["expected"]), case)


if __name__ == "__main__":
    unittest.main()
