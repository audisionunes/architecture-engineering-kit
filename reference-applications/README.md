# Reference applications

[Português (Brasil)](README.pt-BR.md)

Modes: Assess, Transform, Govern. These independently understandable Java 17
and Go examples represent the same small legacy quoting service. They use
synthetic data, no external services and no mandatory paid dependencies. They
are separate from the smaller unit fixtures because they combine business
behavior, functional tests and architectural evidence for future maintenance
evaluations. They do not implement modernization workflows or measure model
effectiveness. They provide shared inputs for planned readiness (#44), ROI
(#45), design/modernization workflows (#40/#41), evaluations (#26) and
benchmarks (#46); none of those capabilities is implemented here.

## Business behavior and declared boundaries

A quote accepts 1–1,000,000 cents inclusive. Returning customers receive a
discount equal to `price / 10`, rounded down to whole cents, when the price
is at least 10,000 cents. Others pay the original amount. Receipt text is
`Total: N cents`. The in-memory store saves and retrieves quotes by ID;
unknown IDs are absent. The functional tests cover thresholds, rounding,
invalid input, receipt text and storage.

The synthetic project constraint is that quote calculation must not depend on
receipt formatting infrastructure. The Go rule
[`QUOTE-BOUNDARY`](go/policy.json) makes `domain -> audit` a violation;
`storage -> domain` is allowed. The Java ArchUnit test declares the analogous
`domain -> infrastructure` direction forbidden. Java also has an observed
domain/infrastructure cycle. These are violations of this fixture's explicit
constraints, not universal architecture rules. Whether a different module
split would improve maintenance is a hypothesis requiring context.

Go's external `domain_test` imports storage, which imports domain. Tests are
excluded from graph schema 2 production scope, so this is **not** a production
cycle. Both apps use ordinary standard-library dependencies. Java source
analysis uses `java/src/main` as its selected root; Java test code is not part
of that baseline. The Go analyzer root is `go/`, including `go.mod`; its
`_test.go` exclusion is recorded in the graph.

## Reproducible verification

Use an immutable checkout and record its exact revision, toolchain versions
and isolation. From the repository root, after approved Java dependencies have
been provisioned:

```sh
python3 -m unittest discover -s reference-applications -p 'test_*.py'
mvn -o -B -ntp -f reference-applications/java/pom.xml clean test
(cd reference-applications/go && GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off go test ./...)
```

The Python checks call the existing analyzer, metrics, Go policy and fitness
CLIs on these fixtures; expected exit is 0. They do not execute either target
application. One isolated graph-only mutation tests a resolved finding; it is
deliberately nonfunctional and is not a completed refactoring. Maven runs the trusted synthetic Java functional tests and an
ArchUnit **negative-fixture assertion**. Its expected exit is 0 because the
test confirms the known violations with class evidence; this is not a passing
production architecture gate. Java's POM uses the same pinned direct
dependencies/plugins as the [existing reference harness](../harnesses/java-architecture/README.md);
initial provisioning may require an approved artifact repository, and
transitive artifact hashes are not locked. Go uses only the standard library;
the command prevents network dependency and toolchain downloads.

On the checked-in fixtures, the Go graph has two production edges,
`domain -> audit` and `storage -> domain`, no cycle, one excluded test file
and inventory-backed `fmt` imports. Domain package metrics are Ca=1, Ce=1
and instability=0.5. The Go policy returns exit 1 for the observed
`domain/quote.go` finding, without incomplete evidence. Java's production
graph has a domain/infrastructure cycle and domain metrics Ca=1, Ce=1 and
instability=0.5. Its JDK imports remain unresolved in the lexical graph;
abstractness and distance are unavailable, not zero. The ArchUnit test checks
the actual reference classes and expects both a boundary violation and cycle.

## Explicit synthetic baseline

The following POSIX example writes evidence outside the application. It uses
a fixed date **only for this synthetic reproduction** and intentionally
captures known legacy debt. Confirm a clean checkout before using the commit
as the snapshot label:

```sh
REV="$(git rev-parse HEAD)"
OUT="$(mktemp -d)"
python3 reference-applications/go/snapshot.py --snapshot "$REV" > "$OUT/go-snapshot.json"
python3 harnesses/architecture-fitness/fitness.py baseline \
  --snapshot "$OUT/go-snapshot.json" --config reference-applications/go/ratchets.json \
  > "$OUT/go-baseline-candidate.json"
# Review the candidate and its evidence before treating it as a baseline.
python3 harnesses/architecture-fitness/fitness.py evaluate \
  --baseline "$OUT/go-baseline-candidate.json" --current "$OUT/go-snapshot.json" \
  --config reference-applications/go/ratchets.json --date 2026-12-12
```

For the checked-in fixture the snapshot command receives the real policy CLI's
exit 1 and records its violation; a corrected fixture may return 0. It fails
on incomplete/error rather than hiding it. It records the
caller-provided revision label, explicit project scope and SHA-256 identities
of the exact analyzer, inventory, metrics, policy and checker files. These
hashes identify content, not authenticity. Baseline capture returns 0 for the
explicit candidate; evaluation returns 0 with the unchanged finding marked
`tolerated`. It does not mean the legacy violation was fixed. Review and
protect baselines; never silently recapture or overwrite them. Real enforcement
requires an independently trusted UTC date and protected policy, tools,
approval and evidence provenance; see the
[fitness harness](../harnesses/architecture-fitness/README.md).

For Java, use the existing analyzer and metrics without a Go policy:

```sh
python3 plugins/dependency-analyzer/analyzer.py reference-applications/java/src/main > "$OUT/java-graph.json"
python3 plugins/architecture-metrics/metrics.py "$OUT/java-graph.json" --snapshot "$REV" > "$OUT/java-metrics.json"
```

Both commands return 0 for valid input. Record the checkout SHA and the actual
producer versions and scope; unresolved imports and lexical limitations remain
in the outputs. ArchUnit runs separately as above. There is no generic Java
policy adapter or Java finding-level fitness ratchet. Missing Java check
evidence cannot be inferred from the success of the Go baseline.

## Skills and future tasks

Give the same revision, declared boundaries, graph, metrics, functional tests
and limitations to [Architecture Review](../skills/architecture-review/SKILL.md)
or [Modularity Analysis](../skills/modularity-analysis/SKILL.md). Use
[Architecture Decision](../skills/architecture-decision/SKILL.md) to document
alternatives and [Architectural Refactoring](../skills/architectural-refactoring/SKILL.md)
to propose incremental, approved changes. These are analysis instructions,
not independently measured agent results. The
[task catalog](tasks.md) contains bounded future maintenance tasks; separate
[reviewer notes](reviewer-notes.md) are not agent task inputs.

Only the explicitly trusted synthetic fixtures are executed in these examples.
For real projects, require approval before modification and use the host's
approved isolation, trusted CI, specifications and security controls. AEK
complements those controls; it does not replace them. See the
[enterprise security gate](../docs/en/enterprise-adoption-security.md) and
[platform strategy](https://github.com/audisionunes/architecture-engineering-kit/issues/52).
