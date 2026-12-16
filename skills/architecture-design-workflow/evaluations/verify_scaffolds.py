"""Run only explicitly generated synthetic scaffold checks, including failures."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "harnesses/java-architecture"))
from verify_classfiles import check_if_requested, compatibility_release


def run(command, *, cwd=None, env=None, timeout=180):
    return subprocess.run(command, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, timeout=timeout, check=False)


def require(condition, result, message):
    if not condition:
        raise ValueError(message + "\n" + result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=("java", "go"), required=True)
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve(strict=True)
            design = json.loads((HERE / "examples/design.json").read_text(encoding="utf-8"))
            design["approval"] = {"status": "approved", "reference": "synthetic-ci-approval"}
            design_path = root / "approved.json"
            design_path.write_text(json.dumps(design), encoding="utf-8")
            destination = root / "generated"
            generated = run([sys.executable, str(HERE / "scaffold.py"), "--language", args.language,
                             "--design", str(design_path), "--destination", str(destination), "--approve-synthetic"])
            require(generated.returncode == 0, generated, "synthetic generation failed")
            if args.language == "java":
                compatibility_release()
                maven = "mvn.cmd" if sys.platform == "win32" else "mvn"
                command = [maven, "-B", "-ntp", "-f", str(destination / "pom.xml"), "clean", "test"]
                good = run(command)
                require(good.returncode == 0 and "Tests run: 3, Failures: 0, Errors: 0" in good.stdout,
                        good, "Java functional and architecture checks did not pass")
                check_if_requested(destination / "target", [
                    "classes/org/aek/title/domain/Title.class",
                    "test-classes/org/aek/title/ArchitectureTest.class"])
                test = destination / "src/test/java/org/aek/title/TitleTest.java"
                original = test.read_text(encoding="utf-8")
                changed = original.replace('assertEquals("Hello", title.value())', 'assertEquals("WRONG", title.value())')
                if changed == original:
                    raise ValueError("functional negative fixture was not constructed")
                test.write_text(changed, encoding="utf-8")
                bad = run(command)
                require(bad.returncode != 0 and "TitleTest" in bad.stdout and "expected: <WRONG>" in bad.stdout
                        and "COMPILATION ERROR" not in bad.stdout,
                        bad, "Java functional failure was not observed")
                test.write_text(original, encoding="utf-8")
                source = destination / "src/main/java/org/aek/title/domain/Title.java"
                original_source = source.read_text(encoding="utf-8")
                changed_source = original_source.replace(
                    "public record Title(String value) {",
                    "public record Title(String value) { public static Class<?> forbidden() { return org.aek.title.infrastructure.MemoryStore.class; }")
                if changed_source == original_source:
                    raise ValueError("architecture negative fixture was not constructed")
                source.write_text(changed_source, encoding="utf-8")
                bad = run(command)
                require(bad.returncode != 0 and "Architecture Violation" in bad.stdout
                        and "Title" in bad.stdout and "MemoryStore" in bad.stdout
                        and "COMPILATION ERROR" not in bad.stdout,
                        bad, "Java architecture violation was not observed")
            else:
                env = dict(os.environ, GOTOOLCHAIN="local", GOPROXY="off", GOSUMDB="off", GOWORK="off")
                go = "go.exe" if sys.platform == "win32" else "go"
                good = run([go, "test", "./..."], cwd=destination, env=env)
                require(good.returncode == 0 and "example.org/aek/design-title/domain" in good.stdout,
                        good, "Go functional checks did not pass")
                test = destination / "domain/title_test.go"
                original = test.read_text(encoding="utf-8")
                changed = original.replace('title.String() != "Hello"', 'title.String() != "WRONG"')
                if changed == original:
                    raise ValueError("functional negative fixture was not constructed")
                test.write_text(changed, encoding="utf-8")
                bad = run([go, "test", "./..."], cwd=destination, env=env)
                require(bad.returncode != 0 and "unexpected title" in bad.stdout and "FAIL" in bad.stdout,
                        bad, "Go functional failure was not observed")
    except (OSError, UnicodeError, ValueError, subprocess.TimeoutExpired) as error:
        print(str(error), file=sys.stderr)
        return 1
    print("Synthetic " + args.language + " scaffold: passing and expected blocking checks verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
