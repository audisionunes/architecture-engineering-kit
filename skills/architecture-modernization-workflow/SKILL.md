---
name: architecture-modernization-workflow
description: Compose evidence-based brownfield assessment, target alternatives and approved incremental modernization plans for Java and Go.
---

# Architecture modernization workflow

Modes: Assess, Transform, Design, Govern. This is a project-level workflow,
not a replacement for host SDD, orchestration, runtime or security controls.
Diagnosis and planning are read-only by default; ranking a candidate is not
approval to change or execute anything.

## Establish the baseline

Identify authorized repository scope and revision, business objectives,
requirements, invariants, constraints, existing tests and explicit unknowns.
Reuse the schema-2 dependency graph, metrics and
[artifact verifier](../modularity-analysis/verify_evidence.py); compare only
matching scopes, producer versions and independently verified snapshots.
Hashes identify data, not origin. Distinguish measured facts, source
observations, hypotheses, estimates and unavailable runtime evidence.

Use [Modularity Analysis](../modularity-analysis/SKILL.md),
[Design Smell Analysis](../design-smell-analysis/SKILL.md),
[Agentic Readiness](../agentic-readiness/SKILL.md),
[Improvement Prioritization](../architecture-improvement-roi/SKILL.md),
[Architecture Risk](../architecture-risk-analysis/SKILL.md) and
[Architecture Decision](../architecture-decision/SKILL.md) when relevant.
Reuse their contracts and tools instead of re-extracting dependencies or
inventing ROI. Preserve blocked and deferred candidates; do not treat a ranked
candidate as an authorized change.
Ensure each readiness report, prioritization context, modernization manifest
and supplied target design use the same business constraints. Review any
changed constraints and refresh stale artifacts before ranking or approval;
matching text does not replace semantic business review.

## Compare and plan

Accept an applicable [AEK-031 design artifact](../architecture-design-workflow/references/artifact-contract.md)
or an equivalent supplied design, and independently validate business
requirements, constraints, scope and trade-offs. Modernization may also begin
without a target design; record it as unknown. When meaningful, compare
keep-as-is, local improvement and larger alternatives. Do not prescribe a
rewrite, microservices or another style without justification.

Use [Architectural Refactoring](../architectural-refactoring/SKILL.md) to plan
small sustainable steps with stable finding IDs, prerequisites, functional
acceptance, expected metric direction, architecture checks, rollback and stop
conditions. Preserve business behavior, contracts, data and the original
acceptance tests. Obtain explicit human approval for the plan and separately
for execution. Stop on failed checks, incompatible evidence or unapproved
scope. Never modify a target or run its build/hooks without authorization.

## Report and verify

The [handoff contract](references/handoff-contract.md) records scope, evidence,
readiness, candidate backlog, target applicability, decisions, plan, approval,
expected versus actual results, remaining risks and limitations. The
[`assess.py`](assess.py) entry point consumes supplied artifacts and is
read-only; it does not execute or modify a target. Structural validation,
caller approval labels and hashes are not proof of authenticity.

Only after explicit authorization may the separate
[synthetic verification](README.md) run its fixed Java or Go reference
demonstration in isolated temporary copies. Preserve original functional
tests, capture and review any baseline explicitly, and compare compatible
before/after evidence. Java source metrics are lexical; compiled ArchUnit
checks do not implement Java finding-level fitness ratchets. Go policy and
fitness distinguish violations from incomplete evidence. Never silently
recapture or relax a baseline. Use trusted UTC dates for real enforcement.

Follow the [enterprise security gate](../../docs/en/enterprise-adoption-security.md)
and load [task-focused guidance](references/modernization-guide.md) only as
needed. Synthetic tests do not measure agent productivity or model
effectiveness; #26/#46 remain separate.
