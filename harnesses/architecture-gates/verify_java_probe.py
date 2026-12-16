"""Verify that the synthetic ArchUnit violation actually fails Maven."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harnesses/java-architecture"))
from verify_classfiles import check_if_requested, compatibility_release


def expected_failure(code, output):
    # Require the intended failure and its evidence; a failed build is not enough.
    return (code != 0 and "BUILD FAILURE" in output
            and "Architecture Violation" in output
            and "DomainService" in output and "Storage" in output
            and "Tests run: 1, Failures: 1, Errors: 0" in output
            and "COMPILATION ERROR" not in output)


def main():
    try:
        compatibility_release()
        result = subprocess.run(
            ["mvn.cmd" if sys.platform == "win32" else "mvn", "-B", "-ntp", "-f", str(ROOT / "harnesses/java-architecture/pom.xml"),
             "-Dtest=BoundaryViolationProbe", "clean", "test"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180,
            check=False,
        )
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"Java probe could not run: {error}", file=sys.stderr)
        return 1
    try:
        check_if_requested(ROOT / "harnesses/java-architecture/target/test-classes", [
            "org/aek/harness/BoundaryViolationProbe.class", "org/aek/fixture/boundary/domain/DomainService.class"])
    except (OSError, ValueError) as error:
        print(f"Java probe classfile check failed: {error}", file=sys.stderr)
        return 1
    if not expected_failure(result.returncode, result.stdout):
        print(result.stdout, file=sys.stderr)
        print("Java probe did not produce the expected ArchUnit failure.", file=sys.stderr)
        return 1
    print("Java probe blocked with the expected DomainService -> Storage evidence.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
