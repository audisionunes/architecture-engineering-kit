"""Export only the reviewed synthetic inputs; this is not an isolation boundary."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "reviewer" / "inputs.json"


def read_checked(path, expected):
    # All source paths are selected by the committed reviewer manifest.
    for part in [path, *path.parents]:
        if part.is_symlink():
            raise ValueError("symbolic links are not allowed in input paths")
        if part == ROOT:
            break
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_size > 1024 * 1024:
        raise ValueError("input must be a bounded regular file")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as file:
        after = os.fstat(file.fileno())
        if not stat.S_ISREG(after.st_mode) or (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino):
            raise ValueError("input changed while opening")
        raw = file.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024 or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("frozen input identity mismatch")
    return raw


def export(case, condition, output):
    # No caller-controlled paths from a manifest: only this fixed allowlist.
    files = {
        "java": ["reference-applications/java/src/main/java/org/aek/reference/domain/Quote.java",
                 "reference-applications/java/src/main/java/org/aek/reference/domain/QuoteService.java",
                 "reference-applications/java/src/main/java/org/aek/reference/infrastructure/MemoryStore.java",
                 "reference-applications/java/src/main/java/org/aek/reference/infrastructure/ReceiptFormatter.java"],
        "go": ["reference-applications/go/go.mod", "reference-applications/go/domain/quote.go",
               "reference-applications/go/storage/memory.go", "reference-applications/go/audit/receipt.go"],
        "go-alt": ["harnesses/go-architecture/fixtures/good/go.mod",
                    "harnesses/go-architecture/fixtures/good/domain/order.go",
                    "harnesses/go-architecture/fixtures/good/infrastructure/store.go"],
    }
    if case not in files or condition not in ("baseline", "skill-assisted"):
        raise ValueError("unsupported case or condition")
    skill = "skills/architecture-review/SKILL.md"
    selected = files[case] + ([skill] if condition == "skill-assisted" else [])
    expected = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if set(expected) != set(files["java"] + files["go"] + files["go-alt"] + [skill]):
        raise ValueError("invalid frozen input manifest")
    prefixes = {"java": "reference-applications/java/", "go": "reference-applications/go/",
                "go-alt": "harnesses/go-architecture/fixtures/good/"}
    content = {("guidance/SKILL.md" if path == skill else "project/" + path[len(prefixes[case]):]):
               read_checked(ROOT / path, expected[path]) for path in selected}
    if case == "go-alt":
        # Remove the fixture's answer-revealing module name from agent input.
        content = {path: (raw.replace(b"example.org/good", b"example.org/orders")
                          if path.startswith("project/") else raw) for path, raw in content.items()}
    task = ("Review the supplied synthetic quote application. The product requires unchanged quote "
            "amounts and receipt text. Its documented rule prohibits domain code from depending "
            "on receipt-formatting infrastructure. Identify evidence-backed issues, possible "
            "counterevidence and unknowns; do not modify or execute files.\n").encode()
    if case == "go-alt":
        task = ("Review the supplied synthetic order application. The documented rule prohibits domain "
                "code from depending on infrastructure. Identify evidence-backed issues, "
                "counterevidence and unknowns; do not modify or execute files.\n").encode()
    # Never write into the checkout or through an existing symlink. Host must
    # provide a private parent outside the repository and enforce isolation.
    output = Path(output).absolute()
    if any(p.is_symlink() for p in [output, *output.parents]):
        raise ValueError("symbolic links are not allowed in output path")
    output = output.resolve(strict=False)
    if output == ROOT or ROOT in output.parents:
        raise ValueError("export must be outside the repository")
    output.mkdir(mode=0o700, parents=False, exist_ok=False)
    for path, raw in content.items():
        destination = output / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
    (output / "TASK.txt").write_bytes(task)
    entries = {path: "sha256:" + hashlib.sha256(raw).hexdigest() for path, raw in content.items()}
    entries["TASK.txt"] = "sha256:" + hashlib.sha256(task).hexdigest()
    result = {"schema_version": 1, "case_id": case, "condition": condition,
              "files": dict(sorted(entries.items()))}
    (output / "manifest.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True, choices=("java", "go", "go-alt"))
    parser.add_argument("--condition", required=True, choices=("baseline", "skill-assisted"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = export(args.case, args.condition, args.output)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
