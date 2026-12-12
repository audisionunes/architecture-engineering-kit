# Synthetic evaluation protocol

The self-test runs `python3 skills/agentic-readiness/evaluations/evaluate.py --self-test`
from the repository root, offline. It invokes the actual dependency analyzer,
metrics producer, modularity verifier and existing Go boundary checker. No
target application code, model or network is invoked.

The cases are declared in [cases.json](cases.json):

- Java reference: documented domain/infrastructure boundary, observed cycle,
  functional test source as counterevidence, and unresolved lexical evidence.
- Go reference: documented domain/audit boundary, `fmt` classification,
  excluded Go test and functional test source as counterevidence.
- Missing inputs: no invented artifacts, findings or metrics; defer.
- Incompatible inputs: a graph/metrics mismatch is rejected, never combined
  into a verified baseline.
- Compliant Go fixture: existing boundary check passes; workflow source is
  evidence of configuration, not proof of branch protection. Keep is valid.

The script also checks false-positive and false-negative findings, missing
counterevidence and unsupported claims that performance was measured. Synthetic
oracle reports are hand-constructed for scorer self-tests. The optional
`--predictions PATH` reads a JSON object keyed by all case IDs, each containing
a report conforming to the [contract](../references/report-contract.md), and
prints individual validation and expectation checks. A test passing indicates
that the report matched these narrow fixtures; it is not a readiness score,
model benchmark, authentication of evidence or assessment of every free-text
claim. In particular the scorer cannot establish whether test execution,
approval or external provenance actually occurred.
