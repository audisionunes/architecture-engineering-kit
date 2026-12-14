# Skill evaluation harness

[Português (Brasil)](README.pt-BR.md)

Mode: Assess. This offline MVP exports bounded synthetic tasks and scores
externally supplied, reviewer-adjudicated runs. It does not run models, act as
an agent runtime, enforce sandboxing, or establish model effectiveness. The
host owns the model, orchestration, permissions, approved isolation and
security controls ([strategy #52](https://github.com/audisionunes/architecture-engineering-kit/issues/52),
[security gate #53](https://github.com/audisionunes/architecture-engineering-kit/issues/53)).
No provider or paid service is required. Input data and results must be
synthetic or otherwise specifically authorized.

## Isolate and prepare equivalent tasks

Use a reviewed immutable checkout. Keep the entire `reviewer/` directory,
original repository, hidden acceptance tests, expected labels and solutions
outside the agent's accessible filesystem, context, tools and network. A full
checkout contains answers, including other existing evaluator files. The host
must enforce this boundary; filenames and exporter checks alone cannot prevent
leakage, prior model training contamination, retrieval access, or exfiltration.
Inspect the model's actual data flows and never run untrusted code without
separate authorization and approved isolation. Output destinations must be new
directories under a private, trusted parent outside the checkout.

```sh
python3 harnesses/skill-evaluation/export.py --case java --condition baseline --output /private/work/java-baseline
python3 harnesses/skill-evaluation/export.py --case java --condition skill-assisted --output /private/work/java-assisted
python3 harnesses/skill-evaluation/export.py --case go --condition baseline --output /private/work/go-baseline
python3 harnesses/skill-evaluation/export.py --case go-alt --condition skill-assisted --output /private/work/go-alt-assisted
```

Prepare both conditions for each case. The fixed allowlist contains only
necessary source files, task text and, for skill-assisted runs, the existing
Architecture Review skill. The task and source bytes are identical across
conditions; the skill is the only exported guidance difference. The exporter
checks source SHA-256 against `reviewer/inputs.json`, rejects existing output
and symlinks, and writes a `manifest.json` of exported content hashes. Check
the manifest against actual bytes after transport and before agent access;
protect input and reviewer manifests independently. These hashes identify
content and cannot authenticate the checkout, input context or reviewer.
The `go-alt` fixture is a negative case. Labels and source rationale remain
in `reviewer/cases.json`, which is never exported. The exporter renames the
original fixture module in this case to avoid exposing its answer-revealing
name; it hashes the resulting bytes in the manifest. Tests and architecture
checks are held outside the agent workspace, with their frozen identities in
`reviewer/acceptance.json`. Preserve original tests even if a proposed patch
modifies or deletes them; never treat graph-edge deletion as functional proof.
Java's legacy ArchUnit assertion expects a violation, not a passing gate.

## Record and score

See [contract and protocol](contract.md). A reviewer prepares a versioned
protocol with expected findings, frozen acceptance identities and each
condition's input-manifest identity. Record externally supplied outputs,
exact model, tools, settings, permissions, revision, repeat and artifact
identity. Independently adjudicate each claim against evidence; matching a
path or an agent's self-declared label is not sufficient. Record observations
of functional and architecture checks separately, including unavailable
results. Checks are *caller-supplied observations*, not executed or
authenticated by this scorer. Review protected test contents and actual
outputs under host controls before making an acceptance decision.

The example is intentionally synthetic and belongs on the reviewer side:

```sh
python3 harnesses/skill-evaluation/evaluate.py --input harnesses/skill-evaluation/reviewer/synthetic-example.json
python3 -m unittest discover -s harnesses/skill-evaluation -p 'test_*.py'
```

The evaluator reads bounded JSON using the existing policy reader, rejects
duplicate keys and malformed or incompatible artifacts with exit 2 and no
partial JSON. It reports individual results, raw counts, comparable condition
groups, sample sizes, missing/invalid/excluded runs, precision/recall ranges
and sample variance when defined. `null` means unavailable, never zero. A
synthetic self-test is a check of the harness, not a model evaluation.

Use the same source, task, model, toolchain, settings, permissions and protocol
for a comparison; separately verify the host actually supplied the recorded
context. Report confounders and avoid unsupported causal, statistical or
productivity claims. [#46](https://github.com/audisionunes/architecture-engineering-kit/issues/46)
owns the fuller productivity experiment and four-condition design. Handoff
fields cover time, tokens, interventions, correctness and regressions, and
must say `unavailable` when not measured.
