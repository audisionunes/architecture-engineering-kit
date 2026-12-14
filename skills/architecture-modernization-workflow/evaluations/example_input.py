"""Prepare a planning-only synthetic input from the existing reference producers."""
import argparse
import json
from pathlib import Path
import tempfile

from test_assess import manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=("java", "go"), required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        print(json.dumps(manifest(Path(temp), args.language), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
