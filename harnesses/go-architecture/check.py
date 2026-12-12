"""Check project-owned Go boundaries against production-scope graph schema 2."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

MAX_BYTES = 64 * 1024 * 1024
PREFIX = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._~+\-]*(?:/[A-Za-z0-9_][A-Za-z0-9._~+\-]*)*")
RULE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
SCOPE = "go-production-java-all-lexical-v1"
INVENTORY_PATH = Path(__file__).resolve().parents[2] / "plugins/dependency-analyzer/stdlib_go1_23.json"


def in_scope(node, prefix):
    return node == "go:" + prefix or node.startswith("go:" + prefix + "/")


def has_module_prefix(path, module_paths):
    while path:
        if path in module_paths:
            return True
        path = path.rpartition("/")[0]
    return False


def check(graph, rule_id, source, forbidden):
    if not isinstance(rule_id, str) or not RULE_ID.fullmatch(rule_id):
        raise ValueError("invalid rule ID")
    for prefix in (source, forbidden):
        if not isinstance(prefix, str) or len(prefix) > 1024 or not PREFIX.fullmatch(prefix) or ".." in prefix:
            raise ValueError("invalid Go package prefix")
    if not isinstance(graph, dict) or type(graph.get("schema_version")) is not int or graph["schema_version"] != 2:
        raise ValueError("unsupported graph schema")
    inventory = read_graph(INVENTORY_PATH)
    if (not isinstance(inventory, dict) or inventory.get("version") != "go1.23.12"
            or inventory.get("source_commit") != "dd8b7ad9268c2fbde675132a41b4e4da02eef94d"
            or not isinstance(inventory.get("packages"), list)
            or not all(isinstance(p, str) and PREFIX.fullmatch(p) for p in inventory["packages"])):
        raise ValueError("invalid standard library inventory")
    if (graph.get("scope") != SCOPE
            or graph.get("go_stdlib_inventory") != {"version": inventory["version"], "source_commit": inventory["source_commit"]}
            or not isinstance(graph.get("exclusions"), dict)
            or type(graph["exclusions"].get("go_test_files")) is not int
            or graph["exclusions"]["go_test_files"] < 0):
        raise ValueError("missing or incompatible graph scope")
    nodes, edges, unresolved = graph.get("nodes"), graph.get("edges"), graph.get("unresolved_imports")
    limitations = graph.get("limitations")
    modules = graph.get("go_modules")
    if not isinstance(modules, list) or len(modules) > 20000:
        raise ValueError("missing or invalid module metadata")
    seen_modules = set()
    by_file = {}
    for module in modules:
        if (not isinstance(module, dict) or set(module) != {"module", "go_mod", "requires"}
                or not isinstance(module["module"], str) or not PREFIX.fullmatch(module["module"]) or ".." in module["module"]
                or module["module"] in seen_modules or not isinstance(module["go_mod"], str)
                or not module["go_mod"] or module["go_mod"] in by_file or not isinstance(module["requires"], list)
                or not all(isinstance(x, str) and PREFIX.fullmatch(x) and ".." not in x for x in module["requires"])
                or len(set(module["requires"])) != len(module["requires"])):
            raise ValueError("invalid module metadata")
        seen_modules.add(module["module"])
        by_file[module["go_mod"]] = (module["module"], set(module["requires"]))
    if not isinstance(nodes, list) or not all(isinstance(n, str) and n.startswith(("go:", "java:")) and bool(n.split(":", 1)[1]) for n in nodes):
        raise ValueError("invalid graph nodes")
    if len(nodes) != len(set(nodes)) or not isinstance(edges, list) or not isinstance(unresolved, list):
        raise ValueError("invalid graph structure")
    if not isinstance(limitations, list) or not all(isinstance(x, str) for x in limitations) or not isinstance(graph.get("cycles"), list):
        raise ValueError("missing graph limitations or cycles")
    node_set = set(nodes)
    if not any(in_scope(n, source) for n in nodes) or not any(in_scope(n, forbidden) for n in nodes):
        raise ValueError("source and forbidden scopes must both contain observed packages")
    violations, pairs = [], set()
    for edge in edges:
        if not isinstance(edge, dict):
            raise ValueError("invalid edge")
        a, b, evidence = edge.get("source"), edge.get("target"), edge.get("evidence")
        if (not isinstance(a, str) or not isinstance(b, str) or a not in node_set or b not in node_set
                or a == b or edge.get("kind") != "static-import" or not isinstance(evidence, list)
                or not evidence or not all(isinstance(x, str) and x for x in evidence)):
            raise ValueError("invalid edge")
        if (a, b) in pairs:
            raise ValueError("duplicate edge")
        pairs.add((a, b))
        if in_scope(a, source) and in_scope(b, forbidden):
            violations.append({"rule_id": rule_id, "source": a, "target": b, "evidence": sorted(set(evidence))})
    missing = []
    out_of_scope = []
    for item in unresolved:
        if (not isinstance(item, dict) or not isinstance(item.get("source"), str)
                or item["source"] not in node_set or not isinstance(item.get("import"), str)
                or not item["import"] or not isinstance(item.get("files"), list)
                or not item["files"] or not all(isinstance(x, str) and x for x in item["files"])):
            raise ValueError("invalid unresolved import")
        kind, proof, imp = item.get("kind"), item.get("classification_evidence"), item["import"]
        if item["source"].startswith("go:"):
            if not PREFIX.fullmatch(imp) or ".." in imp or "go:" + imp in node_set:
                raise ValueError("invalid unresolved Go import")
            if kind == "stdlib":
                if (imp not in inventory["packages"]
                        or has_module_prefix(imp, seen_modules)
                        or proof != {"inventory": inventory["version"], "source_commit": inventory["source_commit"]}):
                    raise ValueError("invalid standard library evidence")
            elif kind == "declared-external":
                if (not isinstance(proof, dict) or set(proof) != {"module", "go_mod"}
                        or not isinstance(proof["module"], str) or not PREFIX.fullmatch(proof["module"])
                        or not isinstance(proof["go_mod"], str) or not proof["go_mod"]
                        or not in_scope("go:" + imp, proof["module"])
                        or has_module_prefix(imp, seen_modules)
                        or proof["go_mod"] not in by_file
                        or proof["module"] not in by_file[proof["go_mod"]][1]
                        or not in_scope(item["source"], by_file[proof["go_mod"]][0])):
                    raise ValueError("invalid declared external evidence")
            elif kind not in ("internal-unresolved", "unknown") or proof is not None:
                raise ValueError("invalid Go import classification")
            elif kind == "internal-unresolved" and not has_module_prefix(imp, seen_modules):
                raise ValueError("invalid internal import evidence")
        elif kind != "java-unresolved" or proof is not None:
            raise ValueError("invalid Java import classification")
        if in_scope(item["source"], source):
            if kind in ("stdlib", "declared-external") and not in_scope("go:" + imp, forbidden):
                out_of_scope.append(item)
            else:
                missing.append(item)
    violations.sort(key=lambda x: (x["source"], x["target"]))
    missing.sort(key=lambda x: (x["source"], x["import"]))
    canonical = json.dumps(graph, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    status = "incomplete" if missing else "violation" if violations else "pass"
    return {"schema_version": 1, "status": status,
            "rule": {"id": rule_id, "source_prefix": source, "forbidden_prefix": forbidden},
            "graph_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
            "violations": violations, "unresolved_in_source": missing, "input_limitations": limitations,
            "out_of_scope_imports": sorted(out_of_scope, key=lambda x: (x["source"], x["import"])),
            "limitations": ["Lexical observations only; the graph is not a compiler-resolved or complete build."]}


def read_graph(path, *, object_pairs_hook=None):
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("graph must be a regular file")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    with os.fdopen(fd, "rb") as source:
        after = os.fstat(source.fileno())
        if not stat.S_ISREG(after.st_mode) or (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino):
            raise ValueError("graph changed during opening")
        raw = source.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("graph exceeds size limit")
    return json.loads(raw, object_pairs_hook=object_pairs_hook)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("--rule-id", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--forbidden", required=True)
    args = parser.parse_args()
    try:
        result = check(read_graph(args.graph), args.rule_id, args.source, args.forbidden)
    except (OSError, UnicodeError, ValueError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return {"pass": 0, "violation": 1, "incomplete": 2}[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
