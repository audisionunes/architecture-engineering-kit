# Design artifact contract, version 1

The artifact is a JSON object for review and optional #40 consumption; #40 may
also accept equivalent supplied artifacts. It does not require a host SDD
change and does not authorize execution. See
[`design.json`](../examples/design.json) and the alternative
[`alternative-design.json`](../examples/alternative-design.json).

Required top-level fields:

| Field | Purpose |
| --- | --- |
| `schema_version`, `scenario`, `scope` | Version 1, stable scenario ID, revision, supported languages and context. |
| `business_objectives`, `requirements`, `invariants`, `constraints` | Explicit business and engineering inputs with IDs and evidence references where applicable. |
| `workload_assumptions`, `unknowns` | Supplied assumptions and gaps; unknowns may be an explicit empty array. |
| `comparison`, `alternatives` | Whether comparing alternatives is meaningful, rationale, options, trade-offs and one selected proposal. |
| `evidence` | IDs, relative paths and stated facts. Paths and claims need independent verification. |
| `characteristics` | ID, priority, rationale, conflicts, observable acceptance, feasibility and requirement references. |
| `components`, `dependencies`, `contracts` | Modules, responsibilities, data ownership and requirement links; explicit allowed/forbidden directions with rationale; integration contracts. A single-component design may have no dependency entries. |
| `decisions`, `claims`, `risks` | Proposed ADRs, alternatives and requirements; observed/hypothesis/unknown claims with evidence references; risks and mitigations. |
| `verification`, `approval` | Functional and architecture verification plans, prerequisites, and proposed/approved status with reference. |

Use stable IDs and valid references. Supplied requirements or constraints
without recorded evidence references require an explicit unknown; do not
invent a source. Observed claims require evidence references. If comparing alternatives is meaningful, supply at least two and
reference them in each proposed decision; otherwise explain why. Specify
unknowns instead of inventing targets. Architecture characteristics and
component design are integrated here, not separate mandatory skills.

Run `python3 skills/architecture-design-workflow/validate_design.py DESIGN.json`.
Exit 0 means the artifact passed structural checks; 2 means missing, malformed,
duplicate-key or unsupported input and no partial JSON. The validator does not
authenticate facts, determine whether evidence supports a claim, detect every
semantic contradiction or verify approval. The input is a bounded regular file;
the existing policy reader is reused. Compare source revision, scope and
artifacts independently before using them.
