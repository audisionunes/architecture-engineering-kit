import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from scaffold import FILES, generate
from validate_design import read, validate

DESIGN = HERE / "examples/design.json"


def run(*args, expected=0):
    result = subprocess.run([sys.executable, *map(str, args)], text=True, capture_output=True, timeout=30, check=False)
    if result.returncode != expected:
        raise AssertionError((result.returncode, result.stdout, result.stderr))
    return result


def approved_design():
    design = read(DESIGN)
    design["approval"] = {"status": "approved", "reference": "synthetic-test-approval"}
    return design


class DesignTest(unittest.TestCase):
    def test_complete_design_and_explicit_unknowns(self):
        design = read(DESIGN)
        result = validate(design)
        self.assertTrue(result["valid"])
        self.assertEqual(result["approval"]["status"], "proposed")
        self.assertTrue(design["unknowns"])
        self.assertEqual({x["decision"] for x in design["alternatives"]}, {"selected", "deferred"})
        self.assertEqual(json.loads(run(HERE / "validate_design.py", DESIGN).stdout), result)
        single = copy.deepcopy(design)
        single["comparison"] = {"meaningful": False, "rationale": "Synthetic scenario with one feasible option."}
        single["alternatives"] = single["alternatives"][:1]
        single["decisions"][0]["alternatives"] = ["ALT1"]
        self.assertTrue(validate(single)["valid"])
        unreferenced = copy.deepcopy(design)
        unreferenced["evidence"] = []
        for item in unreferenced["requirements"] + unreferenced["constraints"]:
            item["evidence_ids"] = []
        unreferenced["claims"][0]["evidence_ids"] = []
        self.assertTrue(validate(unreferenced)["valid"])
        unreferenced["unknowns"] = []
        with self.assertRaisesRegex(ValueError, "explicit unknown"):
            validate(unreferenced)
        alternate = read(HERE / "examples/alternative-design.json")
        self.assertTrue(validate(alternate)["valid"])
        self.assertEqual(alternate["alternatives"][1]["decision"], "selected")
        self.assertEqual(alternate["dependencies"], [])

    def test_missing_constraints_and_unsupported_assertions_fail(self):
        original = read(DESIGN)
        invalids = []
        missing = copy.deepcopy(original)
        missing["constraints"] = []
        invalids.append(missing)
        no_support = copy.deepcopy(original)
        no_support["claims"] = [{"statement": "Guaranteed performance.", "kind": "observed", "evidence_ids": []}]
        invalids.append(no_support)
        conflicting = copy.deepcopy(original)
        conflicting["dependencies"].append({**conflicting["dependencies"][0], "policy": "forbidden"})
        invalids.append(conflicting)
        alternative = copy.deepcopy(original)
        alternative["alternatives"] = alternative["alternatives"][:1]
        invalids.append(alternative)
        for design in invalids:
            with self.subTest(design=design), self.assertRaises(ValueError):
                validate(design)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "design.json"
            path.write_text(json.dumps(missing), encoding="utf-8")
            self.assertEqual(run(HERE / "validate_design.py", path, expected=2).stdout, "")
            path.write_text('{"schema_version":1,"schema_version":1}', encoding="utf-8")
            self.assertIn("duplicate", run(HERE / "validate_design.py", path, expected=2).stderr)

    def test_no_write_without_approval_or_on_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp).resolve(strict=True)
            dest = parent / "not-created"
            command = (HERE / "scaffold.py", "--language", "go", "--design", parent / "missing.json",
                       "--destination", dest)
            denied = run(*command, expected=2)
            self.assertIn("approve-synthetic", denied.stderr)
            self.assertFalse(dest.exists())
            with self.assertRaisesRegex(ValueError, "record approval"):
                generate("go", read(DESIGN), dest, True)
            self.assertFalse(dest.exists())
            changed = approved_design()
            changed["business_objectives"] = ["Different application."]
            with self.assertRaisesRegex(ValueError, "unmodified"):
                generate("go", changed, dest, True)
            self.assertFalse(dest.exists())
            alternate = read(HERE / "examples/alternative-design.json")
            alternate["approval"] = {"status": "approved", "reference": "synthetic-test-approval"}
            with self.assertRaisesRegex(ValueError, "unmodified"):
                generate("go", alternate, dest, True)
            with self.assertRaisesRegex(ValueError, "absolute new directory"):
                generate("go", approved_design(), Path("relative"), True)
            with self.assertRaisesRegex(ValueError, "parent traversal"):
                generate("go", approved_design(), parent / ".." / "escape", True)
            dest.mkdir()
            marker = dest / "keep.txt"
            marker.write_text("untouched", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "already exists"):
                generate("go", approved_design(), dest, True)
            self.assertEqual(marker.read_text(encoding="utf-8"), "untouched")
            (parent / ".git").mkdir()
            with self.assertRaisesRegex(ValueError, "Git checkout"):
                generate("go", approved_design(), parent / "inside", True)
            self.assertFalse((parent / "inside").exists())

    def test_approved_synthetic_scaffolds_are_exact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve(strict=True)
            for language in ("go", "java"):
                dest = root / language
                generated = generate(language, approved_design(), dest, True)
                self.assertEqual(tuple(generated), FILES[language])
                for path in generated:
                    self.assertEqual((dest / path).read_bytes(), (HERE / "templates" / language / path).read_bytes())
                self.assertIn("Status: proposed", (dest / "ADR-0001.md").read_text(encoding="utf-8"))

    def test_symlinked_parent_is_rejected_when_supported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve(strict=True)
            real, link = root / "real", root / "link"
            real.mkdir()
            try:
                link.symlink_to(real, target_is_directory=True)
            except OSError:
                self.skipTest("symlink creation unavailable")
            with self.assertRaisesRegex(ValueError, "symbolic links"):
                generate("go", approved_design(), link / "generated", True)
            self.assertFalse((real / "generated").exists())

    def test_go_policy_metrics_and_explicit_fitness_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve(strict=True)
            target = root / "generated"
            generate("go", approved_design(), target, True)
            analyzer = ROOT / "plugins/dependency-analyzer/analyzer.py"
            graph = json.loads(run(analyzer, target).stdout)
            self.assertEqual(graph["schema_version"], 2)
            self.assertEqual(graph["exclusions"]["go_test_files"], 1)
            self.assertEqual(graph["cycles"], [])
            self.assertTrue(any(x["kind"] == "stdlib" and x["import"] == "fmt" for x in graph["unresolved_imports"]))
            graph_path = root / "graph.json"
            graph_path.write_text(json.dumps(graph), encoding="utf-8")
            metrics = json.loads(run(ROOT / "plugins/architecture-metrics/metrics.py", graph_path,
                                     "--snapshot", "synthetic-design-v1").stdout)
            policy_path = target / "policy.json"
            policy = json.loads(policy_path.read_text(encoding="utf-8"))
            policy_tool = ROOT / "harnesses/architecture-policy/engine.py"
            result = json.loads(run(policy_tool, "--graph", graph_path, "--policy", policy_path,
                                    "--date", "2026-12-12").stdout)
            self.assertEqual(result["decision"], "pass")
            snapshot = {"schema_version": 1, "snapshot": "synthetic-design-v1", "scope": "synthetic-title-production",
                        "tools": {x: "synthetic-v1" for x in ("analyzer", "metrics", "policy", "java")},
                        "policy": policy, "policy_result": result, "metrics": metrics, "java": {}}
            snapshot_path, baseline_path = root / "snapshot.json", root / "baseline.json"
            snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
            fitness = ROOT / "harnesses/architecture-fitness/fitness.py"
            base = run(fitness, "baseline", "--snapshot", snapshot_path, "--config", target / "ratchets.json")
            baseline_path.write_text(base.stdout, encoding="utf-8")
            evaluated = json.loads(run(fitness, "evaluate", "--baseline", baseline_path, "--current", snapshot_path,
                                       "--config", target / "ratchets.json", "--date", "2026-12-12").stdout)
            self.assertEqual(evaluated["decision"], "pass")
            # Deliberately make a forbidden import in this temporary synthetic copy.
            domain_file = target / "domain/title.go"
            content = domain_file.read_text(encoding="utf-8").replace('import (', 'import (\n _ "example.org/aek/design-title/storage"')
            domain_file.write_text(content, encoding="utf-8")
            graph_path.write_text(run(analyzer, target).stdout, encoding="utf-8")
            violation = json.loads(run(policy_tool, "--graph", graph_path, "--policy", policy_path,
                                       "--date", "2026-12-12", expected=1).stdout)
            self.assertEqual(violation["decision"], "violation")
            self.assertEqual(violation["rules"][0]["findings"][0]["evidence"], ["domain/title.go"])


if __name__ == "__main__":
    unittest.main()
