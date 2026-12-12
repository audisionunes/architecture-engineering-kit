# ADR-0002: Architecture lifecycle operating modes

- Status: Proposed
- Date: 2026-12-12

## Context and constraints

Java and Go users need design, assessment, modernization and governance aligned to business outcomes. Preserve local-first execution, bilingual user documentation, and explicit approval before target application changes.

## Options considered

Assessment-only scope limits support for implementation decisions and modernization. Lifecycle modes provide explicit entry points while allowing existing capabilities to remain independently usable.

## Decision and trade-offs

Adopt Design, Assess, Transform and Govern. Each capability declares applicable modes. Select styles based on requirements, constraints, evidence and trade-offs. This increases documentation and evaluation maintenance.

## Consequences and risks

Greenfield and brownfield work require distinct evidence and verification. Existing capabilities must state their scope. No style is mandatory without justification.

## Verification and fitness functions

Review capability declarations and bilingual documentation. Evaluate future workflows using synthetic Java and Go scenarios, preserving behavior and measured baselines for transformations. Record unavailable evidence and never fabricate results.

## Revisit trigger

Revisit when user evidence identifies missing lifecycle coverage or an operating mode cannot be maintained.
