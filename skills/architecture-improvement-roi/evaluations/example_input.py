"""Generate synthetic prioritization input using the real reference producers."""
import json
from pathlib import Path
import tempfile

from test_prioritize import candidate, evidence_reports


def main():
    with tempfile.TemporaryDirectory() as temp:
        reports = evidence_reports(Path(temp))
        for entry in reports:
            entry["provenance"]["reference"] = "Synthetic scenario assumption; not an authentication."
        data = {"schema_version": 1, "reports": reports, "candidates": [
            candidate("GO-EXAMPLE", "go"),
            candidate("JAVA-EXAMPLE", "java", "low", "low", "low", "high"),
        ]}
        print(json.dumps(data, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
