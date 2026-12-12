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
MODULE_PATH = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9._~+\-]*(?:/[A-Za-z0-9_][A-Za-z0-9._~+\-]*)*$")
SCOPE = "go-production-java-all-lexical-v1"
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_FILES = 20000
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_ENTRIES = 100000
MAX_DIRECTORIES = 10000


def go_requirements(content):
    """Read simple go.mod require directives, without resolving modules."""
    required = set()
    in_block = False
    for raw in mask_literals(content, keep_strings=True).splitlines():
        line = raw.strip()
        if not line:
            continue
        if in_block:
            if line == ")":
                in_block = False
                continue
            parts = line.split()
        elif re.match(r"^require\b", line):
            rest = line[len("require"):].strip()
            if rest == "(":
                in_block = True
                continue
            parts = rest.split()
        else:
            continue
        if len(parts) != 2 or not MODULE_PATH.fullmatch(parts[0]) or ".." in parts[0] or not parts[1].startswith("v"):
            raise ValueError("unsupported go.mod require directive")
        required.add(parts[0])
    if in_block:
        raise ValueError("unterminated go.mod require block")
    return required


def matching_prefix(path, candidates):
    while path:
        if path in candidates:
            return path
        path = path.rpartition("/")[0]
    return None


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
    pending = [root]
    entries_seen = 0
    directories_seen = 1
    while pending:
        directory = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                entries_seen += 1
                if entries_seen > MAX_ENTRIES:
                    raise ValueError("filesystem entry limit exceeded")
                path = Path(entry.path)
                if entry.is_symlink() or getattr(path, "is_junction", lambda: False)():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    directories_seen += 1
                    if directories_seen > MAX_DIRECTORIES:
                        raise ValueError("directory limit exceeded")
                    if entry.name not in (".git", "vendor", "node_modules"):
                        pending.append(path)
                elif path.suffix in (".java", ".go") or entry.name == "go.mod":
                    yield path


def mask_literals(text, keep_strings=False):
    """Mask comments and optionally literals without changing offsets or lines."""
    output = list(text)
    i = 0
    while i < len(text):
        start = i
        if text.startswith("//", i):
            end = text.find("\n", i)
            i = len(text) if end < 0 else end
            mask = True
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end < 0:
                raise ValueError("unterminated block comment")
            i = end + 2
            mask = True
        elif text.startswith('"""', i):
            i += 3
            while i < len(text) and not text.startswith('"""', i):
                i += 2 if text[i] == "\\" else 1
            if i >= len(text):
                raise ValueError("unterminated text block")
            i += 3
            mask = not keep_strings
        elif text[i] in ('"', "'", "`"):
            quote = text[i]
            i += 1
            while i < len(text) and text[i] != quote:
                i += 2 if text[i] == "\\" and quote != "`" else 1
            if i >= len(text):
                raise ValueError("unterminated literal")
            i += 1
            mask = not keep_strings
        else:
            i += 1
            continue
        if mask:
            for j in range(start, i):
                if text[j] not in "\r\n":
                    output[j] = " "
    return "".join(output)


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
    requirements = {}
    inventory = json.loads(read_file(Path(__file__).with_name("stdlib_go1_23.json")))
    if (inventory.get("version") != "go1.23.12"
            or inventory.get("source_commit") != "dd8b7ad9268c2fbde675132a41b4e4da02eef94d"
            or not isinstance(inventory.get("packages"), list)
            or not all(isinstance(p, str) and MODULE_PATH.fullmatch(p) for p in inventory["packages"])
            or len(set(inventory["packages"])) != len(inventory["packages"])):
        raise ValueError("invalid Go standard library inventory")
    stdlib = set(inventory["packages"])
    total = sum(path.lstat().st_size for path in files)
    if total > MAX_TOTAL_BYTES:
        raise ValueError("total input size limit exceeded")
    for path in files:
        if path.name == "go.mod":
            module_content = read_file(path)
            match = MODULE.search(mask_literals(module_content))
            if match and MODULE_PATH.fullmatch(match.group(1)) and ".." not in match.group(1):
                if match.group(1) in modules.values():
                    raise ValueError(f"duplicate Go module path: {match.group(1)}")
                modules[path.parent] = match.group(1)
                requirements[path.parent] = go_requirements(module_content)
            else:
                raise ValueError(f"invalid go.mod: {path.relative_to(root)}")
    parsed = []
    excluded_tests = 0
    module_paths = set(modules.values())
    nodes = set()
    for path in files:
        if path.name == "go.mod":
            continue
        if path.name.endswith("_test.go"):
            excluded_tests += 1
            continue
        original = read_file(path)
        content = mask_literals(original)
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
            import_text = mask_literals(original, keep_strings=True)
            declarations = re.finditer(r"(?m)^[ \t]*import\b", content)
            for declaration in declarations:
                m = GO_IMPORTS.match(import_text, declaration.start())
                if m is None:
                    raise ValueError(f"unsupported Go import syntax: {relative}")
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
        parsed.append((node, relative, imports, module_dir if path.suffix == ".go" else None))
    links = {}
    unresolved = {}
    for source, path, imports, module_dir in parsed:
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
                if source.startswith("java:"):
                    kind, provenance = "java-unresolved", None
                elif matching_prefix(imp, module_paths):
                    kind, provenance = "internal-unresolved", None
                elif imp in stdlib:
                    kind, provenance = "stdlib", inventory["version"]
                else:
                    matched = matching_prefix(imp, requirements[module_dir])
                    kind = "declared-external" if matched else "unknown"
                    provenance = matched
                metadata = (module_dir / "go.mod").relative_to(root).as_posix() if kind == "declared-external" else ""
                key = (source, imp, kind, provenance or "", metadata)
                unresolved.setdefault(key, set()).add(path)
            elif target != source:
                links.setdefault((source, target), set()).add(path)
    return {
        "schema_version": 2,
        "scope": SCOPE,
        "exclusions": {"go_test_files": excluded_tests},
        "go_stdlib_inventory": {"version": inventory["version"], "source_commit": inventory["source_commit"]},
        "go_modules": [{"module": module, "go_mod": (directory / "go.mod").relative_to(root).as_posix(),
                        "requires": sorted(requirements[directory])}
                       for directory, module in sorted(modules.items(), key=lambda x: x[1])],
        "nodes": sorted(nodes),
        "edges": [{"source": a, "target": b, "kind": "static-import", "evidence": sorted(links[a, b])}
                  for a, b in sorted(links)],
        "cycles": cycles(nodes, set(links)),
        "unresolved_imports": [{"source": a, "import": b, "kind": kind,
                                "classification_evidence":
                                    {"inventory": evidence, "source_commit": inventory["source_commit"]} if kind == "stdlib" else
                                    {"module": evidence, "go_mod": metadata} if kind == "declared-external" else None,
                                "files": sorted(unresolved[a, b, kind, evidence, metadata])}
                               for a, b, kind, evidence, metadata in sorted(unresolved)],
        "limitations": ["Static imports only; external, dynamic and implicit dependencies are not resolved.",
                        "Java imports are lexical package candidates, not type-resolved findings.",
                        "Java package resolution is lexical; Go build tags are not evaluated.",
                        "Go _test.go files are excluded; external and standard library package existence is not verified."],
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
