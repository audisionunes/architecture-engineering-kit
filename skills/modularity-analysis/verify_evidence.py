"""Check artifact consistency; external revision and scope evidence remain necessary."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

LIMIT = 64 * 1024 * 1024


def load_json(path):
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("artifact must be a regular file")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    with os.fdopen(fd, "rb") as source:
        current = os.fstat(source.fileno())
        if not stat.S_ISREG(current.st_mode) or (before.st_dev, before.st_ino) != (current.st_dev, current.st_ino):
            raise ValueError("artifact changed during opening")
        raw = source.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("artifact exceeds size limit")
    return json.loads(raw)


def verify(graph, metrics, expected_snapshot, graph_scope, metrics_scope):
    if not all(isinstance(x, str) and x.strip() for x in (expected_snapshot, graph_scope, metrics_scope)):
        raise ValueError("snapshot and both scope records are required")
    if not isinstance(graph, dict) or type(graph.get("schema_version")) is not int or graph["schema_version"] != 2 or not isinstance(metrics, dict) or type(metrics.get("schema_version")) is not int or metrics["schema_version"] != 2:
        raise ValueError("unsupported artifact schema")
    provenance = metrics.get("provenance")
    packages = metrics.get("packages")
    nodes = graph.get("nodes")
    if not isinstance(provenance, dict) or not isinstance(packages, list) or not isinstance(nodes, list):
        raise ValueError("missing artifact fields")
    names = [item.get("package") if isinstance(item, dict) else None for item in packages]
    if not all(isinstance(x, str) for x in nodes + names) or len(set(nodes)) != len(nodes) or len(set(names)) != len(names):
        raise ValueError("invalid package list")
    canonical = json.dumps(graph, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    checks = {
        "graph_digest": digest == provenance.get("graph_sha256"),
        "graph_schema": type(provenance.get("graph_schema_version")) is int and graph["schema_version"] == provenance["graph_schema_version"],
        "measurement": metrics.get("measurement") == "observed_internal_package_imports",
        "snapshot_label": expected_snapshot == provenance.get("snapshot"),
        "scope_records": graph_scope == metrics_scope,
        "artifact_scope": graph.get("scope") == "go-production-java-all-lexical-v1" and provenance.get("scope") == graph.get("scope"),
        "package_set": set(nodes) == set(names),
    }
    return {"consistent": all(checks.values()), "checks": checks,
            "limitation": "Snapshot and scope labels are caller-supplied; verify independently. Metric values are not recalculated or authenticated."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("metrics", type=Path)
    parser.add_argument("--snapshot", required=True)
    parser.add_argument("--graph-scope", required=True)
    parser.add_argument("--metrics-scope", required=True)
    args = parser.parse_args()
    try:
        result = verify(load_json(args.graph), load_json(args.metrics), args.snapshot,
                        args.graph_scope, args.metrics_scope)
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["consistent"] else 1


if __name__ == "__main__":
    sys.exit(main())
