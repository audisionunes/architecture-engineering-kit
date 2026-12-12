"""Verify that the synthetic ArchUnit violation actually fails Maven."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def expected_failure(code, output):
    # Require the intended failure and its evidence; a failed build is not enough.
    return (code != 0 and "BUILD FAILURE" in output
            and "Architecture Violation" in output
            and "DomainService" in output and "Storage" in output
            and "Tests run: 1, Failures: 1, Errors: 0" in output
            and "COMPILATION ERROR" not in output)


def main():
    try:
        result = subprocess.run(
            ["mvn.cmd" if sys.platform == "win32" else "mvn", "-B", "-ntp", "-f", str(ROOT / "harnesses/java-architecture/pom.xml"),
             "-Dtest=BoundaryViolationProbe", "test"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"Java probe could not run: {error}", file=sys.stderr)
        return 1
    if not expected_failure(result.returncode, result.stdout):
        print(result.stdout, file=sys.stderr)
        print("Java probe did not produce the expected ArchUnit failure.", file=sys.stderr)
        return 1
    print("Java probe blocked with the expected DomainService -> Storage evidence.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
