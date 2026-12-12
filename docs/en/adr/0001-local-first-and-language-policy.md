# ADR-0001 — Local-first and language policy

- Status — Proposed
- Date — 2026-12-12

[Português (Brasil)](../../pt-BR/adr/0001-local-first-and-language-policy.md) · [Architecture principles](../architecture-principles.md)

## Context and constraints

Contributors should be able to inspect architecture and reproduce core checks with synthetic data on their own machines. The project focuses on Java and Go, and its users need guidance in English and Brazilian Portuguese.

## Options considered

- Hosted-first execution would centralize setup, with recurring service, connectivity and data-sharing requirements.
- Local-first execution with optional integrations supports local reproduction and keeps hosted workflow features available when explicitly enabled.
- Supporting additional ecosystem languages from the start would broaden coverage and increase the test and maintenance workload.

## Decision and trade-offs

- Keep core analysis and verification runnable locally after documented setup, with no hosted accounts or paid services required. Initial tool and dependency downloads may require network access. Document network-dependent checks and provide an offline core path using synthetic data.
- Make hosted integrations opt-in. Document the destination, required credentials and data sent before enabling them. Keep proprietary code, private data and credentials out of repository fixtures. Hosted CI can repeat local checks and add GitHub-specific checks where documented.
- Support Java and Go as the target ecosystems for first-party architecture checks and reference applications. Supporting scripts may use other languages when already available in the documented toolchain. Expansion of first-party ecosystem support requires a separate decision and maintenance evidence.
- Keep English canonical and update user-facing PT-BR counterparts in the same PR for policy or workflow changes.

## Consequences and risks

Contributors need documented toolchains and setup instructions. Offline runs will have less coverage for checks dependent on hosted metadata. Supporting two ecosystems and two documentation languages calls for parallel examples, tests and review.

## Verification and fitness functions

For each new core feature, document tool versions, setup and a local command. After provisioning dependencies, run the command with outbound network access disabled, no hosted credentials and a synthetic fixture. For rule-based checks, exercise both a compliant and a noncompliant case. Record expected outputs and any hosted-only coverage. Review both language versions for matching commands, requirements and limitations. The repository currently provides policy guidance. Run these checks as implementations land.

## Revisit trigger

Revisit when evidence shows a core capability cannot run locally, a supported ecosystem cannot be maintained, or maintainers can commit to testing and owning another ecosystem.
