---
name: architectural-refactoring
description: Use when planning incremental architectural improvements for existing or proposed Java and Go systems.
---

# Architectural refactoring

Modes: Assess, Design, Transform (planning). Produce a reviewable plan only. Do not modify the target, execute project code or perform a refactoring. Each execution step requires explicit scoped authorization and remains outside this skill.

## Establish the baseline

1. Identify the revision and source scope, business purpose and invariants, public APIs and contracts, data integrity, deployments and operational constraints. Inspect authorized evidence, existing tests and documented exceptions. Classify measured evidence, source observations, hypotheses and unavailable information. Record stable finding IDs and source locations.
2. Compose existing Architecture Review, Decision, Risk, Domain Boundary Review, Modularity Analysis and Design Smell Analysis as appropriate. Reuse Dependency Analyzer and Architecture Metrics instead of recalculating them. Verify graph/metric digest, scope, revision and producer using the modularity evidence procedure and independent records. Missing or conflicting evidence remains unverified. Proposed designs have no measured baseline unless evidence exists.
3. Identify characterization gaps as prerequisites. Record current behavior, relevant contract and data checks, and reproducible verification commands only when known. Never invent test commands, measurements or thresholds.

## Compare and prioritize

Compare keep-as-is, localized refactoring and a larger justified alternative against business requirements. Explain change impact, risk, effort, confidence, reversibility and dependencies. Prefer the smallest sustainable change. Do not prescribe a rewrite, a distributed architecture or module split without evidence. Treat ROI as directional when benefit and effort are estimates; do not claim measured savings or productivity. Coordinate future ranking with #45 without implementing it.

## Plan contract

Provide as-is evidence, target alternatives and a prioritized ordered list. Each step contains:

- Stable step and finding IDs, bounded scope and dependencies.
- Preconditions, missing characterization tests, and business, contract, data and deployment invariants.
- Explicit acceptance criteria and existing verification commands or clearly marked planned checks.
- Expected metric direction and compatible before/after scope and tool versions, or unavailable with a reason.
- Regression gates, stop conditions and a feasible rollback procedure.
- Required human approval and the exact proposed action. Changes to business semantics, schemas, APIs or deployment boundaries require separate approval.

Treat the [template](templates/plan.md) as a suggested structure. The current #39 fitness harness is planned, not implemented. Use existing tests or identify planned checks and block execution until required checks exist. Stop on a failed or unverifiable required gate. A plan is not permission to execute. Refer to [guidance](references/planning-guide.md) and [evaluation](evaluations/README.md).

In greenfield work, identify the proposal as proposed and avoid presenting predicted metrics as observations. Preserve Java and Go idioms, existing behavior and deployment constraints. Deliver the smallest useful plan that can be reviewed and reversed.
