"""Calculate package metrics from production-scope graph schema version 2."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


MAX_INPUT_BYTES = 64 * 1024 * 1024


def measure(graph, snapshot):
    if not isinstance(graph, dict) or type(graph.get("schema_version")) is not int or graph["schema_version"] != 2:
        raise ValueError("unsupported or missing dependency graph schema version")
    if (graph.get("scope") != "go-production-java-all-lexical-v1"
            or not isinstance(graph.get("exclusions"), dict)
            or type(graph["exclusions"].get("go_test_files")) is not int
            or graph["exclusions"]["go_test_files"] < 0
            or graph.get("go_stdlib_inventory") != {"version": "go1.23.12", "source_commit": "dd8b7ad9268c2fbde675132a41b4e4da02eef94d"}
            or not isinstance(graph.get("go_modules"), list)):
        raise ValueError("unsupported or missing graph scope")
    if not isinstance(snapshot, str) or not snapshot.strip():
        raise ValueError("snapshot identifier is required")
    nodes, edges = graph.get("nodes"), graph.get("edges")
    unresolved, limits = graph.get("unresolved_imports"), graph.get("limitations")
    if not isinstance(nodes, list) or not all(isinstance(n, str) and n.startswith(("java:", "go:")) and bool(n.split(":", 1)[1]) for n in nodes):
        raise ValueError("invalid nodes")
    if len(set(nodes)) != len(nodes):
        raise ValueError("duplicate nodes")
    if not isinstance(edges, list) or not isinstance(unresolved, list) or not isinstance(limits, list) or not all(isinstance(s, str) for s in limits) or not isinstance(graph.get("cycles"), list):
        raise ValueError("invalid edges, unresolved imports or limitations")
    node_set = set(nodes)
    pairs = set()
    incoming = {node: set() for node in nodes}
    outgoing = {node: set() for node in nodes}
    for edge in edges:
        if not isinstance(edge, dict):
            raise ValueError("invalid edge")
        source, target = edge.get("source"), edge.get("target")
        evidence = edge.get("evidence")
        if (not isinstance(source, str) or not isinstance(target, str)
                or source not in node_set or target not in node_set or source == target
                or edge.get("kind") != "static-import" or not isinstance(evidence, list)
                or not evidence or not all(isinstance(s, str) and s for s in evidence)):
            raise ValueError("invalid edge")
        if (source, target) in pairs:
            raise ValueError("duplicate edge")
        pairs.add((source, target))
        outgoing[source].add(target)
        incoming[target].add(source)
    for item in unresolved:
        if (not isinstance(item, dict) or not isinstance(item.get("source"), str)
                or item["source"] not in node_set or not isinstance(item.get("import"), str)
                or not item["import"]
                or item.get("kind") not in ("stdlib", "declared-external", "internal-unresolved", "unknown", "java-unresolved")
                or not isinstance(item.get("files"), list) or not item["files"]
                or not all(isinstance(x, str) and x for x in item["files"])):
            raise ValueError("invalid unresolved import")

    canonical = json.dumps(graph, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    results = []
    for node in sorted(nodes):
        ca = len(incoming[node])
        ce = len(outgoing[node])
        denominator = ca + ce
        results.append({
            "package": node,
            "ca": ca,
            "ce": ce,
            "instability": ce / denominator if denominator else None,
            "instability_unavailable_reason": None if denominator else "zero_coupling",
            "abstractness": None,
            "distance": None,
            "type_metrics_unavailable_reason": "type_evidence_not_available",
        })
    return {
        "schema_version": 2,
        "measurement": "observed_internal_package_imports",
        "provenance": {
            "snapshot": snapshot,
            "graph_schema_version": graph["schema_version"],
            "scope": graph["scope"],
            "graph_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
            "unresolved_import_count": len(unresolved),
            "uncertain_import_count": sum(item["kind"] in ("internal-unresolved", "unknown", "java-unresolved") for item in unresolved),
            "input_limitations": limits,
        },
        "limitations": [
            "Counts describe observed internal imports, not complete semantic dependencies.",
            "Type-level evidence is unavailable; abstractness and distance are not calculated.",
            "Component and system metrics are not computed.",
        ],
        "packages": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("--snapshot", required=True, help="caller-supplied snapshot identifier")
    args = parser.parse_args()
    try:
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        before = args.graph.lstat()
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("graph must be a regular file")
        descriptor = os.open(args.graph, flags)
        with os.fdopen(descriptor, "rb") as source:
            current = os.fstat(source.fileno())
            if not stat.S_ISREG(current.st_mode) or (before.st_dev, before.st_ino) != (current.st_dev, current.st_ino):
                raise ValueError("graph changed during opening")
            data = source.read(MAX_INPUT_BYTES + 1)
        if len(data) > MAX_INPUT_BYTES:
            raise ValueError("input graph exceeds size limit")
        graph = json.loads(data)
        result = measure(graph, args.snapshot)
    except (OSError, UnicodeError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
