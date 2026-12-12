# Future product acceptance scenarios

These scenarios define intended end-to-end product acceptance. They are not implemented or evaluated yet.

## Greenfield

Given business requirements and constraints, the workflow proposes and justifies an architecture, generates a functional Java or Go project structure after explicit approval, validates architectural constraints, and documents decisions and trade-offs. Synthetic cases must show the generated project builds and its architecture checks pass, and that a deliberate violation fails.

## Brownfield

Given an existing application, the workflow assesses coupling, cohesion and design concerns, establishes deterministic baseline metrics, and proposes a target architecture. After explicit approval it performs incremental refactorings while preserving behavior, contracts and data integrity. It compares before and after metrics under matching scope and tool versions, then checks for regressions. Characterization tests, contracts, data checks and an intentional architecture violation provide evidence. Missing metrics are recorded as unavailable.
