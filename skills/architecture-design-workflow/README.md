# Architecture design workflow

[Português (Brasil)](README.pt-BR.md)

Modes: Design, Assess, Transform, Govern. Use this lightweight workflow to
turn supplied business requirements and constraints into a reviewable
architecture proposal. Architecture characteristics and component design are
integrated here; no separate mandatory skill, host SDD, orchestration or
runtime is introduced. Read the [skill](SKILL.md), then the
[artifact contract](references/artifact-contract.md) and only the relevant
[design guidance](references/design-guide.md).

Planning is read-only. Record objectives, functional requirements, invariants,
constraints, workload assumptions and unknowns. Derive prioritized
characteristics with acceptance and verification feasibility, compare
meaningful alternatives, and trace responsibilities, ownership, dependency
rules, integration contracts, proposed ADRs, risks and checks. Never invent
numeric SLOs or assume a style. A ranked recommendation is not authorization.
The versioned artifact can be supplied to #40, which may also accept equivalent
artifacts and remains independently usable. See the [modernization workflow](../architecture-modernization-workflow/README.md).

## Review the synthetic proposals

The [brief](examples/brief.md), [two-package proposal](examples/design.json)
and [single-component alternative](examples/alternative-design.json) are
synthetic planning inputs. Both compare the same plausible options; they select
different designs to illustrate contextual trade-offs, not a universal rule.
Neither asserts a production workload or measured performance.

~~~sh
python3 skills/architecture-design-workflow/validate_design.py skills/architecture-design-workflow/examples/design.json
python3 skills/architecture-design-workflow/validate_design.py skills/architecture-design-workflow/examples/alternative-design.json
python3 -m unittest discover -s skills/architecture-design-workflow/evaluations -p 'test_*.py'
~~~

The validator returns 0 for structurally valid artifacts and 2 for missing,
invalid or unsupported input. It checks references and explicit fields, not
whether a source, claim, approval or proposed architecture is true. In
particular, a referenced but irrelevant source cannot substantiate a claim.
Confirm evidence, revision and constraints independently. No target code or
build is executed by the validator or artifact tests.

## Explicitly authorized synthetic generation

The generator supports **only** the unmodified built-in two-package title
design, in Java or Go; it is not a generic scaffold generator. It never executes
the generated code or captures a fitness baseline. It requires Python 3.9 or
later. An explicit
`--approve-synthetic` flag and a design with `approval.status: approved`
and a nonempty approval reference are both required. The approval field is a
caller assertion, not an independently authenticated approval.

After a person explicitly authorizes this synthetic example, copy the proposal
outside the target and manually record the approval and reference in its
`approval` object. The destination must be an absolute, **new** directory
outside an existing Git checkout; its parent must exist and contain no
symlinks/junctions in its ancestor path. Existing destinations are never
overwritten. For example, after reviewing and updating the copied approval:

~~~sh
DESIGN_SANDBOX="$(mktemp -d)"
DESIGN_SANDBOX="$(cd "$DESIGN_SANDBOX" && pwd -P)"
cp skills/architecture-design-workflow/examples/design.json "$DESIGN_SANDBOX/approved.json"
# After explicit authorization, record approved status and reference in that copy.
python3 skills/architecture-design-workflow/scaffold.py --language go --design "$DESIGN_SANDBOX/approved.json" --destination "$DESIGN_SANDBOX/generated-go" --approve-synthetic
~~~

Use `--language java` and a different new destination for Java. The command
returns 0 on success and 2 on denial/error. An I/O failure after creation can
leave a partial new directory; inspect it before any cleanup. Filesystem
checks do not eliminate all races: use an approved isolated environment with
no concurrent untrusted writers, as required by the
[enterprise security gate](../../docs/en/enterprise-adoption-security.md).

Each generated example includes a proposed ADR and functional tests. Java
uses the existing ArchUnit/JUnit versions and a real direction/cycle test.
Go uses schema-2 production graphs, an explicit boundary policy and the
existing policy and fitness contracts. See each generated README and the
[fitness documentation](../../harnesses/architecture-fitness/README.md).
No baseline is silently created or relaxed; creation and review are explicit.
Use a trusted UTC clock for real enforcement; fixed dates in these examples
exist only for synthetic reproducibility. Java finding-level ratchets and a
generic Java policy adapter remain unsupported.

## Reproducible synthetic verification

The following commands explicitly execute only newly generated synthetic code
in temporary directories, including expected functional and architecture
failures. Run them only in approved isolation:

~~~sh
python3 skills/architecture-design-workflow/evaluations/verify_scaffolds.py --language java
python3 skills/architecture-design-workflow/evaluations/verify_scaffolds.py --language go
~~~

Java requires Java 17 and Maven with approved dependencies provisioned; the
POM reuses the existing harness's direct versions, while transitive hashes are
not locked. Go uses only its standard library and disables network dependency
and toolchain downloads in the test. The unit suite also calls the actual
analyzer, policy, metrics and fitness CLIs with an explicitly captured
temporary synthetic baseline, and checks a forbidden edge. These tests do not
prove real-project compliance or model effectiveness. See the
[evaluation protocol](evaluations/README.md).

The architectural reasoning draws on Richards and Ford, *Fundamentals of
Software Architecture*, second edition, chapters 2, 4–5, 8, 19, 21 and 27.
The schema, fixed scaffold and rules are original AEK implementation choices,
not text or numerical guidance reproduced from the book.
