# Synthetic verification

Run `python3 -m unittest discover -s skills/architecture-improvement-roi/evaluations -p 'test_*.py'`
from the repository root. Tests call the actual analyzer, metrics producer and
modularity verifier on the Java and Go reference apps, then construct reports
that satisfy the existing readiness contract. Fixture task judgments in
[task-evidence.md](fixtures/task-evidence.md) are supplied hypothetical
inputs, not observed frequencies, costs, approvals or productivity.

Checks cover a small high-estimate candidate versus a costly low-confidence
one, ties and sensitivity, unknown frequency/effort, security and business
vetoes, pending/unknown dependencies, missing and incompatible evidence,
reversibility, no-candidate output, differing task contexts and conventions,
malformed/duplicate input, deterministic output and bounded output. These
checks validate the algorithm and contract; they do not evaluate a model or
prove that a real candidate produces a benefit.

`example_input.py` emits an input using the same real producers and synthetic
judgments. Its provenance and comparability flags are scenario assumptions,
not authentication. The [contract](../references/contract.md) describes
manual inputs and output.
