# Architecture quality gates

These examples exercise the existing [Go policy engine](../architecture-policy/README.md)
and [Java ArchUnit reference](../java-architecture/README.md). Foundation CI runs
them against synthetic AEK fixtures. A passing AEK check confirms the examples
worked; it does **not** attest compliance of a consumer project. Host teams own
their rules, adoption and isolation. AEK complements, rather than replaces,
host-native build, CI and security controls.

## Reproduce the synthetic checks

From the repository root, with Python 3, Java 17 and Maven installed:

```sh
python3 -m unittest discover -s harnesses/architecture-gates -p 'test_*.py'
mvn -B -ntp -f harnesses/java-architecture/pom.xml clean test
python3 harnesses/architecture-gates/verify_java_probe.py
```

The first command invokes the actual analyzer and policy CLI on the good and
bad Go fixtures. It checks pass, violation, unresolved evidence, malformed
input, absent scope and both valid and expired exceptions, including exit
codes and evidence. The fixed evaluation date is solely for reproducible
synthetic tests. The second command checks the compliant Java fixture and
asserts diagnostics for known violations and cycles. The final command runs a
separate intentional ArchUnit failure: it succeeds only when Maven returns
nonzero with the expected rule and class evidence. A compilation failure,
missing tool, timeout or different failure fails the verification.

The Java reference resolves its pinned direct dependencies and build plugins
through Maven; initial setup can require access to approved artifact repositories.
See its README for transitive dependency and host build limitations. No
consumer application is built by these examples.

## Adopting a gate

Define and review a project-owned policy with concrete package boundaries;
the example policy in the policy engine is for the synthetic bad fixture.
Generate a graph from the exact approved snapshot using the dependency analyzer,
then evaluate that graph. For example, the following POSIX commands demonstrate
the intentionally blocking synthetic fixture (the last command exits 1):

```sh
python3 plugins/dependency-analyzer/analyzer.py harnesses/go-architecture/fixtures/bad > graph.json
python3 harnesses/architecture-policy/engine.py \
  --graph graph.json --policy harnesses/architecture-policy/examples/go-policy.json \
  --date 2026-12-12
```

For real enforcement, replace the fixture and policy with approved project
inputs. Obtain `--date` from a **trusted CI UTC clock** on each run, such as
`date -u +%F` within an independently controlled job; never let a contributor
select the date. Fixed dates are for synthetic reproduction only. Generate
evidence and enforce policy for the same identified snapshot and scope; protect
its provenance from substitution. Preserve reports for review as appropriate.
In an existing trusted pipeline, run the analyzer first and stop if it fails;
then invoke the policy CLI with that graph, the approved policy and the trusted
date. Propagate the CLI exit code unchanged rather than converting errors to
success. Run this in the platform's approved isolated environment.
The engine returns 0 for pass (including valid exact exceptions), 1 for
unsuppressed violations, and 2 for incomplete evidence or invalid input.
Treat both 1 and 2 as blocking. Expired exceptions do not suppress a violation.
Do not substitute an old graph or suppress an error to make a gate pass.

For Java, integrate reviewed ArchUnit tests with the host's existing build and
propagate test, compilation and tool failures as blocking. Adapt the reference
to the host build (including Gradle where appropriate); this example uses Maven
and does not supply a generic Java policy-engine adapter. Validate imported
classes and rule scope to avoid vacuous passes.

## Trust and limitations

Protect the enforcement workflow, tool versions, project policies, exception
approvals, trusted clock and evidence provenance against contributor changes;
run the trusted gate independently of pull-request-controlled configuration.
Configure required status checks and branch protections in the host platform
and verify them there: the example does not establish or attest those settings.
Choose the trusted architecture job's exact status name in the repository's
branch protection or ruleset, require it for the protected branch, restrict who
can change or bypass that rule, and test that a failing check blocks a merge.
Use least-privilege credentials, read-only access, bounded timeouts and approved
isolation; do not execute untrusted target builds or scripts with privileged
credentials. Avoid `pull_request_target` for untrusted code. GitHub Actions
used by AEK remain full-SHA pinned with checkout credentials not persisted.

The Go graph is lexical, not compiler-resolved: unknown or potentially in-scope
unresolved imports and missing scope produce incomplete evidence. Known
out-of-scope standard-library and declared-external imports remain reported.
Unsupported constructs and analyzer
limits remain applicable. The Go gate cannot establish runtime behavior or
semantic completeness. Java fixture success likewise does not prove a target's
architecture. See the linked harness and analyzer documentation before relying
on results. For baseline comparisons see the [fitness harness](../architecture-fitness/README.md).
No generic Java policy evaluation is provided.
