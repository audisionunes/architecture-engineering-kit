"""Offline static dependency graph for Go and Java source packages."""

import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys


JAVA_PACKAGE = re.compile(r"\bpackage\s+([\w.]+)\s*;")
JAVA_IMPORT = re.compile(r"\bimport\s+(static\s+)?([\w.]+?)(\.\*)?\s*;")
GO_PACKAGE = re.compile(r"(?m)^\s*package\s+(\w+)\b")
GO_IMPORTS = re.compile(r'(?ms)^\s*import\s*(?:\((.*?)\)|(?:[\w.]+\s+)?"([^"]+)")')
GO_PATH = re.compile(r'(?m)^\s*(?:(?:\w+|\.)\s+)?"([^"]+)"')
MODULE = re.compile(r"(?m)^\s*module\s+([^\s]+)")
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_FILES = 20000
MAX_TOTAL_BYTES = 64 * 1024 * 1024


def read_file(path):
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_FILE_BYTES:
        raise ValueError(f"unsupported or oversized file: {path}")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    try:
        current = os.fstat(fd)
        if not stat.S_ISREG(current.st_mode) or (before.st_dev, before.st_ino) != (current.st_dev, current.st_ino):
            raise ValueError(f"file changed during scan: {path}")
        with os.fdopen(fd, "rb") as source:
            fd = -1
            data = source.read(MAX_FILE_BYTES + 1)
        if len(data) > MAX_FILE_BYTES:
            raise ValueError(f"oversized file: {path}")
        return data.decode("utf-8")
    finally:
        if fd != -1:
            os.close(fd)


def source_files(root):
    def fail(error):
        raise error

    for directory, names, files in os.walk(root, followlinks=False, onerror=fail):
        names[:] = sorted(name for name in names
                          if not (Path(directory) / name).is_symlink()
                          and not getattr(Path(directory) / name, "is_junction", lambda: False)()
                          and name not in (".git", "vendor", "node_modules"))
        for name in sorted(files):
            path = Path(directory) / name
            if (path.suffix in (".java", ".go") or name == "go.mod") and not path.is_symlink():
                yield path


def strip_comments(text):
    # Preserve quoted strings and line breaks while removing comments.
    pattern = r'("(?:\\.|[^"\\])*"|\x27(?:\\.|[^\x27\\])*\x27|`[^`]*`)|//[^\n]*|/\*[\s\S]*?\*/'
    return re.sub(pattern, lambda m: m.group(1) or re.sub(r"[^\n]", " ", m.group()), text)


def cycles(nodes, edges):
    adjacency = {node: [] for node in nodes}
    reverse = {node: [] for node in nodes}
    for source, target in edges:
        adjacency[source].append(target)
        reverse[target].append(source)
    visited = set()
    order = []
    for node in sorted(nodes):
        if node in visited:
            continue
        visited.add(node)
        stack = [(node, iter(sorted(adjacency[node])))]
        while stack:
            current, neighbors = stack[-1]
            nxt = next(neighbors, None)
            if nxt is None:
                order.append(current)
                stack.pop()
            elif nxt not in visited:
                visited.add(nxt)
                stack.append((nxt, iter(sorted(adjacency[nxt]))))
    visited.clear()
    result = []
    for node in reversed(order):
        if node in visited:
            continue
        component, stack = [], [node]
        visited.add(node)
        while stack:
            current = stack.pop()
            component.append(current)
            for nxt in reverse[current]:
                if nxt not in visited:
                    visited.add(nxt)
                    stack.append(nxt)
        if len(component) > 1 or (node, node) in edges:
            result.append(sorted(component))
    return sorted(result)


def analyze(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("target must be a directory")
    files = []
    for path in source_files(root):
        files.append(path)
        if len(files) > MAX_FILES:
            raise ValueError("file limit exceeded")
    modules = {}
    total = sum(path.lstat().st_size for path in files)
    if total > MAX_TOTAL_BYTES:
        raise ValueError("total input size limit exceeded")
    for path in files:
        if path.name == "go.mod":
            match = MODULE.search(strip_comments(read_file(path)))
            if match:
                if match.group(1) in modules.values():
                    raise ValueError(f"duplicate Go module path: {match.group(1)}")
                modules[path.parent] = match.group(1)
            else:
                raise ValueError(f"invalid go.mod: {path.relative_to(root)}")
    parsed = []
    nodes = set()
    for path in files:
        if path.name == "go.mod":
            continue
        content = strip_comments(read_file(path))
        relative = path.relative_to(root).as_posix()
        if path.suffix == ".java":
            match = JAVA_PACKAGE.search(content)
            if not match:
                raise ValueError(f"missing or unsupported Java package: {relative}")
            node = "java:" + match.group(1)
            matches = list(JAVA_IMPORT.finditer(content))
            if len(re.findall(r"\bimport\s+", content)) != len(matches):
                raise ValueError(f"unsupported Java import syntax: {relative}")
            imports = [(m.group(2), bool(m.group(3)), bool(m.group(1))) for m in matches]
        else:
            match = GO_PACKAGE.search(content)
            module = next((modules[p] for p in (path.parent, *path.parents) if p in modules), None)
            if not match or not module:
                raise ValueError(f"missing Go package or module: {relative}")
            module_dir = next(p for p in (path.parent, *path.parents) if p in modules)
            suffix = path.parent.relative_to(module_dir).as_posix()
            node = "go:" + module + ("/" + suffix if suffix != "." else "")
            imports = []
            matches = list(GO_IMPORTS.finditer(content))
            if len(re.findall(r"(?m)^\s*import\b", content)) != len(matches):
                raise ValueError(f"unsupported Go import syntax: {relative}")
            for m in matches:
                if m.group(1) is None:
                    imports.append(m.group(2))
                else:
                    for line in m.group(1).splitlines():
                        if line.strip():
                            item = GO_PATH.fullmatch(line)
                            if not item:
                                raise ValueError(f"unsupported Go import syntax: {relative}")
                            imports.append(item.group(1))
        nodes.add(node)
        parsed.append((node, relative, imports))
    links = {}
    unresolved = set()
    for source, path, imports in parsed:
        for imp in imports:
            if source.startswith("java:"):
                name, wildcard, is_static = imp
                # Static and wildcard imports are reported without guessing their owner.
                target = None if wildcard or is_static else "java:" + name.rpartition(".")[0]
                if target not in nodes:
                    target = None
                imp = name + (".*" if wildcard else "")
            else:
                target = "go:" + imp if "go:" + imp in nodes else None
            if target is None:
                unresolved.add((source, imp))
            elif target != source:
                links.setdefault((source, target), set()).add(path)
    return {
        "schema_version": 1,
        "nodes": sorted(nodes),
        "edges": [{"source": a, "target": b, "kind": "static-import", "evidence": sorted(links[a, b])}
                  for a, b in sorted(links)],
        "cycles": cycles(nodes, set(links)),
        "unresolved_imports": [{"source": a, "import": b} for a, b in sorted(unresolved)],
        "limitations": ["Static imports only; external, dynamic and implicit dependencies are not resolved.",
                        "Java imports are lexical package candidates, not type-resolved findings.",
                        "Java package resolution is lexical; Go build tags and tests are not evaluated."],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(analyze(args.root), ensure_ascii=False, indent=2))
    except (OSError, UnicodeError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

