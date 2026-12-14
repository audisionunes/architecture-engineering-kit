# Task-focused modernization guidance

Begin with the business behavior and allowed scope, not a preferred style.
Inventory the relevant entry points, contracts, tests, ownership and observed
dependencies. Record evidence provenance and competing explanations. A
coupling metric or package name alone does not establish cohesion, change cost,
runtime behavior or agent productivity.

Compare keeping the current structure, an incremental local change and a
larger option when meaningful. Explain trade-offs, requirements, unresolved
dependencies and reasons to defer. A supplied target design must explicitly
address the same business requirements, constraints and language scope;
matching labels do not authenticate semantic applicability. If no target is
available, record the gap and continue only with supported assessment.

Before execution, obtain separate human approval of the plan and execution
scope. Choose the smallest sustainable step with functional acceptance,
expected metric direction, architecture checks, rollback and stop conditions.
Preserve original acceptance tests independently; a failing legacy
architecture assertion that intentionally checks debt must be reported as
such, not silently deleted or presented as passing compliance.

After an approved change, record source/content identities, tool versions,
scope, unchanged functional tests, actual results and remaining limitations.
Go schema-2 policy and fitness distinguish resolved debt, new/worsened
violations and incomplete evidence. Java lexical metrics and compiled ArchUnit
are different evidence; generic Java policy execution and finding-level
fitness ratchets are not implemented. No universal metric threshold or model
performance claim follows from an improvement in a synthetic example.
