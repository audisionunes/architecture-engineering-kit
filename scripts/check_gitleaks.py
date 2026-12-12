"""Smoke test Gitleaks without storing a token-shaped fixture in Git."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    binary = Path(sys.argv[1]).resolve(strict=True)
    with TemporaryDirectory() as directory:
        fixture = Path(directory) / "fixture.txt"
        command = [str(binary), "dir", "--verbose", "--redact", "--exit-code", "17", directory]
        fixture.write_text("example = ordinary public text\n", encoding="utf-8")
        subprocess.run(command, check=True)

        fake_token = "gh" + "p_" + "r9Qv5Az8LX2sjEw3N6kCT4BY7FpmUD1gxH0Z"
        fixture.write_text(f"github_token = {fake_token}\n", encoding="utf-8")
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 17 or "github-pat" not in result.stderr + result.stdout:
            raise SystemExit(f"Expected the GitHub PAT rule, exit 17, got {result.returncode}")
        if fake_token in result.stderr + result.stdout:
            raise SystemExit("Synthetic token was not redacted")
        print("Gitleaks detected and redacted the synthetic token.")


if __name__ == "__main__":
    main()
