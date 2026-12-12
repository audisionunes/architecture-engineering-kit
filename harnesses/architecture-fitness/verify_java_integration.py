"""Exercise real synthetic Maven checks as explicitly scoped fitness evidence."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

from fitness import compare
from test_fitness import CONFIG, DATE, ROOT, baseline, make_snapshot

sys.path.insert(0, str(ROOT / "harnesses/architecture-gates"))
from verify_java_probe import expected_failure


def maven(*args):
    executable = "mvn.cmd" if sys.platform == "win32" else "mvn"
    return subprocess.run([executable, "-B", "-ntp", "-f",
                           str(ROOT / "harnesses/java-architecture/pom.xml"), *args],
                          capture_output=True, text=True, timeout=180, check=False)


def evidence(revision, status, output):
    return {"status": status, "snapshot": revision, "scope": "synthetic-go",
            "sha256": hashlib.sha256(output.encode("utf-8")).hexdigest()}


def main():
    good = maven("test")
    bad = maven("-Dtest=BoundaryViolationProbe", "test")
    if (good.returncode != 0 or "BUILD SUCCESS" not in good.stdout
            or "Tests run: 3, Failures: 0, Errors: 0" not in good.stdout
            or not expected_failure(bad.returncode, bad.stdout + bad.stderr)):
        print(good.stdout + good.stderr + bad.stdout + bad.stderr, file=sys.stderr)
        return 1
    config = {**CONFIG, "java_checks": ["reference"]}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        old = make_snapshot(root, "old", java={"reference": evidence("old", "pass", good.stdout)})
        current = make_snapshot(root, "new", java={"reference": evidence("new", "violation", bad.stdout)})
        captured = baseline(old, config)
        if compare(captured, current, config, DATE)["decision"] != "violation":
            return 1
        current["java"] = {}
        if compare(captured, current, config, DATE)["decision"] != "incomplete":
            return 1
        current["java"] = {"reference": evidence("new", "pass", good.stdout)}
        if compare(captured, current, config, DATE)["decision"] != "pass":
            return 1
    print("Real Java reference pass, expected violation and missing evidence verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
