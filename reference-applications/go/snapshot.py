"""Assemble evidence for this synthetic Go fixture, without capturing a baseline."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DATE = "2026-12-12"  # Reproducibility for this synthetic fixture only.


def tool_id(*paths):
    h = hashlib.sha256()
    for path in paths:
        h.update(path.encode("utf-8") + b"\0")
        h.update((ROOT / path).read_bytes())
        h.update(b"\0")
    return "sha256:" + h.hexdigest()


def invoke(args, allowed):
    result = subprocess.run([sys.executable, *map(str, args)], capture_output=True,
                            text=True, timeout=30, check=False)
    if result.returncode not in allowed:
        raise ValueError(f"producer failed ({result.returncode}): {result.stderr}")
    return json.loads(result.stdout), result.returncode


def snapshot(revision):
    graph, _ = invoke([ROOT / "plugins/dependency-analyzer/analyzer.py", HERE], {0})
    policy = json.loads((HERE / "policy.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as temp:
        graph_path = Path(temp) / "graph.json"
        graph_path.write_text(json.dumps(graph), encoding="utf-8")
        metrics, _ = invoke([ROOT / "plugins/architecture-metrics/metrics.py", graph_path,
                             "--snapshot", revision], {0})
        result, code = invoke([ROOT / "harnesses/architecture-policy/engine.py",
                               "--graph", graph_path, "--policy", HERE / "policy.json",
                               "--date", DATE], {0, 1})
        if result.get("decision") != {0: "pass", 1: "violation"}[code]:
            raise ValueError("inconsistent policy decision")
    tools = {
        "analyzer": tool_id("plugins/dependency-analyzer/analyzer.py",
                            "plugins/dependency-analyzer/stdlib_go1_23.json"),
        "metrics": tool_id("plugins/architecture-metrics/metrics.py"),
        "policy": tool_id("harnesses/architecture-policy/engine.py",
                          "harnesses/go-architecture/check.py",
                          "plugins/dependency-analyzer/stdlib_go1_23.json"),
        "java": "not-run",
    }
    return {"schema_version": 1, "snapshot": revision, "scope": "reference-go-production",
            "tools": tools, "policy": policy, "policy_result": result, "metrics": metrics, "java": {}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", required=True, help="synthetic fixture revision label")
    args = parser.parse_args()
    try:
        print(json.dumps(snapshot(args.snapshot), ensure_ascii=True, indent=2))
    except (OSError, UnicodeError, ValueError, subprocess.TimeoutExpired) as error:
        print(str(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
