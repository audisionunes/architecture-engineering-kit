# Task-focused design guidance

Use only the sections relevant to the supplied task and constraints.

## Characteristics and trade-offs

Translate business concerns into observable architectural characteristics.
Document why each matters, where characteristics conflict, what would count as
acceptance and whether the available environment can verify it. Examples of
potential evidence include approved business scenarios, resilience tests or
operational constraints. Do not invent latency, uptime, cost or workload
targets. Leave missing operational evidence as an unknown.

## Alternatives and components

Consider a simple design first and compare other plausible options when the
decision merits it. A modular monolith, single component or distributed system
is a contextual choice, not a default. Map responsibilities and contracts
to requirements. Record data ownership and integration semantics where they
exist; avoid inventing services, interfaces or data stores for hypothetical
scale. Document dependency direction and its rationale, including intentional
exceptions.

## Verification and lifecycle handoff

Trace proposed ADRs, risks and checks to supplied requirements. A proposed
design is not proof that code or tests exist. Distinguish the Go lexical
production graph and policy from Java compiled ArchUnit checks. The separate
modernization workflow may consume this artifact or equivalent supplied
artifacts; it can also start independently. Approval, baseline review, runtime
isolation and host controls remain the adopter's responsibility.

The book's chapters 2, 4–5, 8, 19, 21 and 27 inform architectural thinking,
characteristics, components, style trade-offs and decisions. The schema,
synthetic constraints and validation policy are AEK choices.
