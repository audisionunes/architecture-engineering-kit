# Synthetic modernization verification

Run `python3 -m unittest discover -s skills/architecture-modernization-workflow/evaluations -p 'test_*.py'`.
Tests build planning inputs from actual #27 Java and Go graph/metrics producers
and #44/#45 contracts. They exercise equivalent and #41 target designs, an
independent entry without a target, mismatched scope/hash/requirements,
missing or conflicting business constraints even with execution approval,
blocked candidates, invalid JSON and missing
execution/baseline authorization. The assessor itself executes no target code.

The reviewer-only `reviewer/verify_synthetic.py` requires explicit flags and
uses only fixed reference files in temporary copies. For Java it runs the
unchanged functional suite and expected legacy ArchUnit evidence, performs a
small behavior-preserving refactor, then runs the same functional tests and a
separate passing ArchUnit rule. Deliberate functional and architecture
regressions must fail with expected diagnostics. Source/test identities,
lexical metrics and actual tool versions are recorded.

For Go, it runs the unchanged functional suite before and after a small
refactor, compares the baseline finding with the committed
`reviewer/go-baseline-expectation.json`, captures a single temporary baseline
only with `--review-baseline`, verifies the finding resolves, then checks a
new violation blocks and unknown evidence remains incomplete. It also
introduces a deliberate functional regression. A flag is not authenticated
human approval; no real-project baseline is created or relaxed.

Java requires an approved Java 17/Maven environment and provisioned
dependencies. Go disables dependency and toolchain network downloads. All
executed code is synthetic, in temporary copies. Do not include
`reviewer/` in future agent-visible benchmark inputs; a full checkout can
expose the solution. These checks do not demonstrate model effectiveness.
