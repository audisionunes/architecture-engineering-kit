# Architecture improvement ROI

[Português (Brasil)](README.pt-BR.md)

Modes: Assess, Design, Transform, Govern. This original AEK extension helps
people order bounded improvement candidates from supplied readiness reports
and task evidence. Its result is a directional decision aid, not measured
financial ROI, productivity or an automatic change. Use the concise
[skill](SKILL.md), then load the [contract](references/contract.md) and, when
useful, the [decision guide](references/decision-guide.md).

The tool reuses the [readiness report validator](../agentic-readiness/references/report-contract.md)
and stable finding IDs. Each estimate needs a rationale and evidence reference;
unknown values are not filled in. A validator or hash cannot authenticate a
report, its source revision, approval or the truth of a judgment. A caller must
independently confirm provenance and comparability. Security and business
vetoes, pending dependencies and irreversible work are blocked; missing or
incompatible evidence and unknown inputs are deferred. Risk, reversibility,
verification, experiment and keep/defer options stay visible.

The heuristic maps low, medium, high to 1, 2, 3 and computes
`(impact × frequency × confidence) / effort` as an exact fraction for
eligible candidates. These are ordinal categories, not equal-interval
measurements. Ties share a rank; inspect sensitivity to plausible alternative
estimates. Cross-repository comparisons require caller-confirmed comparable
task scope and identical declared workflow, purpose, constraints and
convention. Otherwise the output separates groups. A shared label or a score
does not prove comparability.

## Reproduce the synthetic example

From the repository root:

```sh
ROI_EXAMPLE_DIR="$(mktemp -d)"
python3 skills/architecture-improvement-roi/evaluations/example_input.py > "$ROI_EXAMPLE_DIR/input.json"
python3 skills/architecture-improvement-roi/prioritize.py --input "$ROI_EXAMPLE_DIR/input.json" > "$ROI_EXAMPLE_DIR/backlog.json"
python3 -m unittest discover -s skills/architecture-improvement-roi/evaluations -p 'test_*.py'
```

The generator calls existing read-only analyzer, metrics and artifact-verifier
commands on the Java and Go reference applications. Its two candidate
estimates and caller-confirmation flags are **fictional scenario inputs**,
documented in [task evidence](evaluations/fixtures/task-evidence.md), not
observed frequency, approval or measured gain. The example ranks
`GO-EXAMPLE` before `JAVA-EXAMPLE` under those supplied assumptions; it
does not establish a real-world priority. The test suite covers ties,
sensitivity, blocked/deferred items, no candidates, scope separation and
malformed input. No model is evaluated.

The CLI returns 0 when a report was generated, including when every candidate
is blocked or deferred; this is not a CI compliance decision. Invalid input,
duplicate keys, unsupported input schema or size-limit errors return 2 with no
partial JSON. An empty candidate list yields `no_candidates: true`, not proof
that a repository needs no improvements. See the
[input/output contract](references/contract.md) for exact fields, output
limits and null ranks.

## Scope and security

Use only authorized evidence and approved isolation. The tool reads one JSON
file and does not scan or execute target repositories. Do not execute target
builds or hooks without permission; obtain explicit approval before modifying
an application and preserve behavior, contracts and data. No mandatory paid
service, network, new runtime or SDD workflow is required. The host owns
orchestration, permissions and security controls ([#52](https://github.com/audisionunes/architecture-engineering-kit/issues/52),
[#53](../../docs/en/enterprise-adoption-security.md)).

The tool cannot determine whether supplied rationales, approvals, graph
provenance or comparable scopes are true. It does not produce measured ROI or
agent productivity; actual outcomes require a separate experiment (#46).
