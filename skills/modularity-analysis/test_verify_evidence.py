import copy
import hashlib
import json
import unittest

from verify_evidence import verify


class EvidenceTest(unittest.TestCase):
    def test_consistency_and_conflicts(self):
        graph = {"schema_version": 2, "scope": "go-production-java-all-lexical-v1", "nodes": ["go:a"], "edges": []}
        digest = hashlib.sha256(json.dumps(graph, sort_keys=True, ensure_ascii=False,
                                           separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
        metrics = {"schema_version": 2, "measurement": "observed_internal_package_imports",
                   "packages": [{"package": "go:a"}],
                   "provenance": {"graph_sha256": digest, "graph_schema_version": 2, "snapshot": "abc", "scope": graph["scope"]}}
        self.assertTrue(verify(graph, metrics, "abc", "src", "src")["consistent"])
        self.assertFalse(verify(graph, metrics, "other", "src", "src")["consistent"])
        self.assertFalse(verify(graph, metrics, "abc", "src", "other")["consistent"])
        changed = copy.deepcopy(graph)
        changed["edges"] = [{"source": "go:a", "target": "go:b"}]
        self.assertFalse(verify(changed, metrics, "abc", "src", "src")["consistent"])
        metrics["packages"] = [{"package": "go:b"}]
        self.assertFalse(verify(graph, metrics, "abc", "src", "src")["consistent"])
        with self.assertRaises(ValueError):
            verify(graph, metrics, "abc", "", "src")
        with self.assertRaises(ValueError):
            verify({**graph, "schema_version": 1}, metrics, "abc", "src", "src")
        metrics["provenance"]["scope"] = "other"
        self.assertFalse(verify(graph, metrics, "abc", "src", "src")["consistent"])


if __name__ == "__main__":
    unittest.main()
