"""Generate only the approved built-in synthetic title scaffold."""
import argparse
import copy
import os
from pathlib import Path
import sys

from validate_design import read, validate

HERE = Path(__file__).resolve().parent
FILES = {
    "go": (
        "go.mod", "README.md", "README.pt-BR.md", "ADR-0001.md", "policy.json", "ratchets.json",
        "domain/title.go", "domain/title_test.go", "storage/memory.go",
    ),
    "java": (
        "pom.xml", "README.md", "README.pt-BR.md", "ADR-0001.md", "src/main/java/org/aek/title/domain/Title.java",
        "src/main/java/org/aek/title/infrastructure/MemoryStore.java",
        "src/test/java/org/aek/title/TitleTest.java",
        "src/test/java/org/aek/title/ArchitectureTest.java",
    ),
}


def destination_parent(destination):
    if not destination.is_absolute() or ".." in destination.parts or destination.name in ("", ".", ".."):
        raise ValueError("destination must be an absolute new directory without parent traversal")
    parent = destination.parent
    if not parent.is_dir():
        raise ValueError("destination parent must already exist")
    for path in (parent, *parent.parents):
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            raise ValueError("symbolic links and junctions in destination path are not allowed")
        if (path / ".git").exists():
            raise ValueError("destination must be outside an existing Git checkout")
    if destination.exists() or destination.is_symlink():
        raise ValueError("destination already exists")
    return parent.resolve(strict=True)


def generate(language, design, destination, approved):
    if not approved:
        raise ValueError("explicit --approve-synthetic is required")
    validate(design)
    if design["approval"]["status"] != "approved":
        raise ValueError("design must record approval")
    canonical = read(HERE / "examples/design.json")
    supplied = copy.deepcopy(design)
    supplied["approval"] = canonical["approval"]
    if supplied != canonical:
        raise ValueError("only the unmodified built-in synthetic design is supported")
    if language not in FILES or language not in design["scope"]["languages"]:
        raise ValueError("unsupported synthetic language")
    destination_parent(destination)
    sources = []
    for relative in FILES[language]:
        source = HERE / "templates" / language / relative
        if source.is_symlink() or not source.is_file():
            raise ValueError("invalid built-in template")
        data = source.read_bytes()
        if len(data) > 512 * 1024:
            raise ValueError("template exceeds size limit")
        sources.append((relative, data))
    destination.mkdir(exist_ok=False)
    root = destination.resolve(strict=True)
    for relative, data in sources:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.parent.resolve(strict=True).is_relative_to(root):
            raise ValueError("destination path escaped the new directory")
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(target, flags, 0o644)
        with os.fdopen(fd, "wb") as output:
            output.write(data)
    return [relative for relative, _ in sources]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", required=True, choices=tuple(FILES))
    parser.add_argument("--design", required=True, type=Path)
    parser.add_argument("--destination", required=True, type=Path)
    parser.add_argument("--approve-synthetic", action="store_true")
    args = parser.parse_args()
    try:
        # Refuse before opening the supplied design when no approval flag is present.
        if not args.approve_synthetic:
            raise ValueError("explicit --approve-synthetic is required")
        paths = generate(args.language, read(args.design), args.destination, True)
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print("Generated approved synthetic " + args.language + " scaffold: " + ", ".join(paths))
    return 0


if __name__ == "__main__":
    sys.exit(main())
