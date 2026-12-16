"""Execute fixed, explicitly authorized modernization demonstrations in temporary copies."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parents[2]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "harnesses/java-architecture"))
from verify_classfiles import check_if_requested, compatibility_release
SOURCES = {
    "go": ("go.mod", "policy.json", "ratchets.json", "domain/quote.go", "domain/quote_test.go",
           "audit/receipt.go", "storage/memory.go"),
    "java": ("pom.xml", "src/main/java/org/aek/reference/domain/Quote.java",
             "src/main/java/org/aek/reference/domain/QuoteService.java",
             "src/main/java/org/aek/reference/infrastructure/MemoryStore.java",
             "src/main/java/org/aek/reference/infrastructure/ReceiptFormatter.java",
             "src/test/java/org/aek/reference/QuoteServiceTest.java",
             "src/test/java/org/aek/reference/ArchitectureEvidenceTest.java"),
}
JAVA_IMPROVED = """package org.aek.reference;
import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import org.junit.jupiter.api.Test;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static com.tngtech.archunit.library.dependencies.SlicesRuleDefinition.slices;
import static org.junit.jupiter.api.Assertions.assertTrue;
class ArchitectureImprovedTest {
    @Test void verifiesDirectionAndCycle() {
        JavaClasses classes = new ClassFileImporter().importPackages("org.aek.reference");
        assertTrue(classes.contain("org.aek.reference.domain.QuoteService"));
        assertTrue(classes.contain("org.aek.reference.infrastructure.MemoryStore"));
        noClasses().that().resideInAPackage("..domain..").should()
            .dependOnClassesThat().resideInAPackage("..infrastructure..").check(classes);
        slices().matching("org.aek.reference.(*)..").should().beFreeOfCycles().check(classes);
    }
}
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def content_id(root, paths):
    h = hashlib.sha256()
    for name in sorted(paths):
        h.update(name.encode("utf-8") + b"\0")
        h.update((root / name).read_bytes())
        h.update(b"\0")
    return "sha256:" + h.hexdigest()


def run(command, *, cwd=None, env=None, expected=0, timeout=180):
    result = subprocess.run(list(map(str, command)), cwd=cwd, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            timeout=timeout, check=False)
    if result.returncode != expected:
        raise ValueError("unexpected command result " + str(result.returncode) + "\n" + result.stdout)
    return result.stdout


def python(*args, expected=0):
    return run([sys.executable, *args], expected=expected, timeout=30)


def copy_reference(language, dest):
    source = ROOT / "reference-applications" / language
    for name in SOURCES[language]:
        path = source / name
        for ancestor in (path, *path.parents):
            if ancestor == ROOT:
                break
            if ancestor.is_symlink() or getattr(ancestor, "is_junction", lambda: False)():
                raise ValueError("synthetic source must not contain symlinks or junctions")
        if not path.is_file() or path.stat().st_size > 2 * 1024 * 1024:
            raise ValueError("invalid synthetic source")
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())


def graph_metrics(root, revision, work):
    graph = json.loads(python(ROOT / "plugins/dependency-analyzer/analyzer.py", root))
    graph_path = work / ("graph-" + revision + ".json")
    graph_path.write_text(json.dumps(graph), encoding="utf-8")
    metrics = json.loads(python(ROOT / "plugins/architecture-metrics/metrics.py", graph_path, "--snapshot", revision))
    return graph, metrics, graph_path


def metric(metrics, package):
    return next(p for p in metrics["packages"] if p["package"] == package)


def java_demo(root, work):
    compatibility_release()
    java = "java.exe" if sys.platform == "win32" else "java"
    maven = "mvn.cmd" if sys.platform == "win32" else "mvn"
    runtime = run([java, "-version"]).splitlines()[0]
    mvn_version = run([maven, "-version"]).splitlines()[0]
    functional = root / "src/test/java/org/aek/reference/QuoteServiceTest.java"
    expected_test_hash = digest(functional.read_bytes())
    legacy_test = root / "src/test/java/org/aek/reference/ArchitectureEvidenceTest.java"
    legacy_test_hash = digest(legacy_test.read_bytes())
    paths = [p for p in SOURCES["java"] if p.startswith("src/main/")]
    before_id = content_id(root, paths)
    before_graph, before_metrics, _ = graph_metrics(root / "src/main", "before-" + before_id[7:], work)
    command = [maven, "-B", "-ntp", "-f", root / "pom.xml"]
    before = run([*command, "-Dtest=QuoteServiceTest,ArchitectureEvidenceTest", "clean", "test"])
    if "Tests run: 3, Failures: 0, Errors: 0" not in before or "BUILD SUCCESS" not in before:
        raise ValueError("baseline Java tests did not run as expected")
    check_if_requested(root / "target", ["classes/org/aek/reference/domain/QuoteService.class",
                                       "test-classes/org/aek/reference/ArchitectureEvidenceTest.class"])
    if not before_graph["cycles"]:
        raise ValueError("expected Java legacy cycle missing")
    source = root / "src/main/java/org/aek/reference/domain/QuoteService.java"
    original = source.read_text(encoding="utf-8")
    import_line = "import org.aek.reference.infrastructure.ReceiptFormatter;\n"
    if original.count(import_line) != 1:
        raise ValueError("unexpected synthetic Java source")
    source.write_text(original.replace(import_line, ""), encoding="utf-8")
    formatter = root / "src/main/java/org/aek/reference/infrastructure/ReceiptFormatter.java"
    domain_formatter = root / "src/main/java/org/aek/reference/domain/ReceiptFormatter.java"
    domain_formatter.write_text(formatter.read_text(encoding="utf-8").replace(
        "package org.aek.reference.infrastructure;", "package org.aek.reference.domain;"), encoding="utf-8")
    improved_test = root / "src/test/java/org/aek/reference/ArchitectureImprovedTest.java"
    improved_test.write_text(JAVA_IMPROVED, encoding="utf-8")
    after_id = content_id(root, paths + ["src/main/java/org/aek/reference/domain/ReceiptFormatter.java"])
    after_graph, after_metrics, _ = graph_metrics(root / "src/main", "after-" + after_id[7:], work)
    after = run([*command, "-Dtest=QuoteServiceTest,ArchitectureImprovedTest", "clean", "test"])
    if "Tests run: 3, Failures: 0, Errors: 0" not in after or "BUILD SUCCESS" not in after:
        raise ValueError("improved Java tests did not run as expected")
    check_if_requested(root / "target", ["classes/org/aek/reference/domain/QuoteService.class",
                                       "test-classes/org/aek/reference/ArchitectureImprovedTest.class"])
    if after_graph["cycles"]:
        raise ValueError("Java lexical cycle remains")
    if digest(functional.read_bytes()) != expected_test_hash or digest(legacy_test.read_bytes()) != legacy_test_hash:
        raise ValueError("baseline Java test source changed")
    clean_source = source.read_text(encoding="utf-8")
    broken = clean_source.replace("priceCents - priceCents / 10", "priceCents")
    if broken == clean_source:
        raise ValueError("Java functional regression not constructed")
    source.write_text(broken, encoding="utf-8")
    failure = run([*command, "-Dtest=QuoteServiceTest", "clean", "test"], expected=1)
    if "QuoteServiceTest" not in failure or "expected:" not in failure or "COMPILATION ERROR" in failure:
        raise ValueError("expected Java functional regression not observed")
    source.write_text(clean_source, encoding="utf-8")
    changed = clean_source.replace("public final class QuoteService {",
        "public final class QuoteService { public static Class<?> forbidden() { return org.aek.reference.infrastructure.MemoryStore.class; }")
    if changed == clean_source:
        raise ValueError("Java architecture regression not constructed")
    source.write_text(changed, encoding="utf-8")
    failure = run([*command, "-Dtest=ArchitectureImprovedTest", "clean", "test"], expected=1)
    if "Architecture Violation" not in failure or "MemoryStore" not in failure or "COMPILATION ERROR" in failure:
        raise ValueError("expected Java architecture regression not observed")
    source.write_text(clean_source, encoding="utf-8")
    name = "java:org.aek.reference.domain"
    return {"before_identity": before_id, "after_identity": after_id,
            "functional_test_sha256": expected_test_hash, "legacy_architecture_test_sha256": legacy_test_hash,
            "build_manifest_sha256": digest((root / "pom.xml").read_bytes()),
            "functional_before": "passed", "functional_after": "passed",
            "legacy_archunit": "expected violation and cycle asserted", "improved_archunit": "passed",
            "functional_regression": {"status": "blocked", "exit_code": 1, "check": "QuoteServiceTest"},
            "architecture_regression": {"status": "blocked", "exit_code": 1, "check": "ArchitectureImprovedTest"},
            "before_metrics": metric(before_metrics, name), "after_metrics": metric(after_metrics, name),
            "before_metric_provenance": before_metrics["provenance"], "after_metric_provenance": after_metrics["provenance"],
            "before_cycles": before_graph["cycles"], "after_cycles": after_graph["cycles"],
            "java_runtime": runtime, "maven": mvn_version,
            "verified_classfile_release": int(os.environ["AEK_JAVA_RELEASE"]) if "AEK_JAVA_RELEASE" in os.environ else None,
            "limitation": "Lexical metrics and compiled ArchUnit differ; no Java finding-level ratchet."}


def go_demo(root, work):
    go = "go.exe" if sys.platform == "win32" else "go"
    env = dict(os.environ, GOTOOLCHAIN="local", GOPROXY="off", GOSUMDB="off", GOWORK="off")
    go_version = run([go, "version"], env=env).strip()
    functional = root / "domain/quote_test.go"
    test_hash = digest(functional.read_bytes())
    paths = ["domain/quote.go", "audit/receipt.go", "storage/memory.go"]
    before_id = content_id(root, paths)
    before = run([go, "test", "./..."], cwd=root, env=env)
    if "example.org/aek/reference-go/domain" not in before:
        raise ValueError("Go functional tests did not run")
    spec = importlib.util.spec_from_file_location("reference_snapshot", ROOT / "reference-applications/go/snapshot.py")
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    producer.HERE = root
    initial = producer.snapshot("before-" + before_id[7:])
    expected = json.loads((HERE / "evaluations/reviewer/go-baseline-expectation.json").read_text(encoding="utf-8"))
    finding = initial["policy_result"]["rules"][0]["findings"][0]
    if (initial["policy_result"]["decision"] != "violation" or finding["identity"] != {
            "rule_id": expected["rule_id"], "source": expected["source"], "target": expected["target"]}
            or finding["evidence"] != expected["evidence"] or finding["suppressed"]):
        raise ValueError("synthetic baseline does not match committed expected finding")
    fitness = ROOT / "harnesses/architecture-fitness/fitness.py"
    snapshot_path, baseline_path = work / "baseline-input.json", work / "baseline.json"
    snapshot_path.write_text(json.dumps(initial), encoding="utf-8")
    captured = python(fitness, "baseline", "--snapshot", snapshot_path, "--config", root / "ratchets.json")
    baseline_path.write_text(captured, encoding="utf-8")
    baseline_hash = digest(baseline_path.read_bytes())
    source = root / "domain/quote.go"
    original = source.read_text(encoding="utf-8")
    if original.count('\n\t"example.org/aek/reference-go/audit"\n') != 1 or original.count("audit.Receipt(total)") != 1:
        raise ValueError("unexpected synthetic Go source")
    changed = original.replace('\n\t"example.org/aek/reference-go/audit"\n', "\n").replace(
        "audit.Receipt(total)", 'fmt.Sprintf("Total: %d cents", total)')
    source.write_text(changed, encoding="utf-8")
    after_id = content_id(root, paths)
    after = run([go, "test", "./..."], cwd=root, env=env)
    if "example.org/aek/reference-go/domain" not in after or digest(functional.read_bytes()) != test_hash:
        raise ValueError("Go functional tests missing or changed")
    current = producer.snapshot("after-" + after_id[7:])
    current_path = work / "current.json"
    current_path.write_text(json.dumps(current), encoding="utf-8")
    result = json.loads(python(fitness, "evaluate", "--baseline", baseline_path, "--current", current_path,
                               "--config", root / "ratchets.json", "--date", "2026-12-12"))
    if result["decision"] != "pass" or result["findings"][0]["status"] != "resolved":
        raise ValueError("Go baseline finding not resolved")
    broken = changed.replace("total -= priceCents / 10", "total = priceCents")
    if broken == changed:
        raise ValueError("Go functional regression not constructed")
    source.write_text(broken, encoding="utf-8")
    failure = run([go, "test", "./..."], cwd=root, env=env, expected=1)
    if "FAIL" not in failure or "expected" not in failure:
        raise ValueError("expected Go functional regression not observed")
    source.write_text(changed, encoding="utf-8")
    regression = root / "domain/sub/legacy.go"
    regression.parent.mkdir(parents=True)
    regression.write_text('package sub\nimport _ "example.org/aek/reference-go/audit"\n', encoding="utf-8")
    reg_id = content_id(root, paths + ["domain/sub/legacy.go"])
    reg = producer.snapshot("regression-" + reg_id[7:])
    current_path.write_text(json.dumps(reg), encoding="utf-8")
    failure = json.loads(python(fitness, "evaluate", "--baseline", baseline_path, "--current", current_path,
                                "--config", root / "ratchets.json", "--date", "2026-12-12", expected=1))
    if failure["decision"] != "violation" or not any(f["status"] == "new" and
            f["current_evidence"] == ["domain/sub/legacy.go"] for f in failure["findings"]):
        raise ValueError("new Go architecture violation was not blocked")
    unknown = root / "domain/unknown.go"
    unknown.write_text('package domain\nimport _ "unknown.example/missing"\n', encoding="utf-8")
    unknown_id = content_id(root, paths + ["domain/sub/legacy.go", "domain/unknown.go"])
    graph, measured, graph_path = graph_metrics(root, "unknown-" + unknown_id[7:], work)
    policy = json.loads(python(ROOT / "harnesses/architecture-policy/engine.py", "--graph", graph_path,
                               "--policy", root / "policy.json", "--date", "2026-12-12", expected=2))
    unknown_snapshot = copy.deepcopy(reg)
    unknown_snapshot["snapshot"] = "unknown-" + unknown_id[7:]
    unknown_snapshot["metrics"] = measured
    unknown_snapshot["policy_result"] = policy
    current_path.write_text(json.dumps(unknown_snapshot), encoding="utf-8")
    incomplete = json.loads(python(fitness, "evaluate", "--baseline", baseline_path, "--current", current_path,
                                   "--config", root / "ratchets.json", "--date", "2026-12-12", expected=2))
    if incomplete["decision"] != "incomplete" or not any(f["status"] == "new" for f in incomplete["findings"]):
        raise ValueError("unknown evidence did not remain incomplete with findings")
    if digest(baseline_path.read_bytes()) != baseline_hash or digest(functional.read_bytes()) != test_hash:
        raise ValueError("baseline or functional test was modified")
    name = "go:example.org/aek/reference-go/domain"
    return {"before_identity": before_id, "after_identity": after_id, "functional_test_sha256": test_hash,
            "go_mod_sha256": digest((root / "go.mod").read_bytes()),
            "policy_sha256": digest((root / "policy.json").read_bytes()),
            "ratchets_sha256": digest((root / "ratchets.json").read_bytes()),
            "baseline_sha256": baseline_hash, "baseline_expectation": "matched committed synthetic finding",
            "baseline_review": "caller-attested synthetic review; approval is not authenticated",
            "functional_before": "passed", "functional_after": "passed",
            "functional_regression": {"status": "blocked", "exit_code": 1, "check": "go test ./..."},
            "baseline_finding": {"identity": finding["identity"], "evidence": finding["evidence"], "after": "resolved"},
            "new_architecture_violation": {"status": "blocked", "exit_code": 1,
                                            "findings": failure["findings"]},
            "unknown_evidence": {"status": "incomplete", "exit_code": 2,
                                 "findings": incomplete["findings"]},
            "before_metrics": metric(initial["metrics"], name), "after_metrics": metric(current["metrics"], name),
            "before_metric_provenance": initial["metrics"]["provenance"],
            "after_metric_provenance": current["metrics"]["provenance"],
            "go_version": go_version,
            "limitation": "Go import evidence is lexical and excludes test files."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=("java", "go"), required=True)
    parser.add_argument("--approve-synthetic", action="store_true")
    parser.add_argument("--review-baseline", action="store_true")
    args = parser.parse_args()
    if not args.approve_synthetic:
        print("explicit --approve-synthetic is required", file=sys.stderr)
        return 2
    if args.language == "go" and not args.review_baseline:
        print("explicit --review-baseline is required for synthetic Go baseline capture", file=sys.stderr)
        return 2
    try:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp).resolve(strict=True)
            root = work / "fixture"
            root.mkdir()
            copy_reference(args.language, root)
            result = java_demo(root, work) if args.language == "java" else go_demo(root, work)
        tools = {p: digest((ROOT / p).read_bytes()) for p in (
            "plugins/dependency-analyzer/analyzer.py", "plugins/dependency-analyzer/stdlib_go1_23.json",
            "plugins/architecture-metrics/metrics.py", "harnesses/architecture-policy/engine.py",
            "harnesses/go-architecture/check.py", "harnesses/architecture-fitness/fitness.py",
            "harnesses/java-architecture/verify_classfiles.py")}
        print(json.dumps({"schema_version": 1, "scope": "isolated synthetic reference production",
                          "approval": "explicit synthetic test flag", "language": args.language,
                          "result": result, "tool_sha256": tools, "python_version": sys.version.split()[0],
                          "limitations": ["Temporary fixture tests do not prove real-project behavior or model effectiveness."]},
                         ensure_ascii=True, indent=2, sort_keys=True))
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, IndexError, StopIteration,
            subprocess.TimeoutExpired, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
