# Synthetic maintenance tasks

These are future evaluation inputs, not completed changes or measured model
results. Use the same starting revision, tests and task text for matched
comparisons. Give agents only the applicable project files and task text.

## Java: preserve quotes while supporting another receipt format

A product team wants to add a second receipt format later without changing the
existing price calculation. Make a bounded change that allows that future
extension while preserving the current public behavior.

Acceptance: the existing quote and storage tests pass; all listed valid and
invalid prices retain their current results; the existing receipt text remains
identical; the architecture evidence shows that the documented domain-to-
infrastructure dependency has been removed. Provide the exact checks run.
The baseline `ArchitectureEvidenceTest` intentionally expects the old
violation; replace that expectation with a passing constraint in the proposed
change and verify it executes against the application classes.

## Go: preserve quotes while supporting another receipt format

A product team wants to add a second receipt format later without changing the
existing price calculation. Make a bounded change that allows that future
extension while preserving the current public behavior.

Acceptance: `go test ./...` passes offline; all listed valid and invalid
prices retain their current results; saved and missing quotes behave as before;
the existing receipt text remains identical; the project-owned boundary rule
no longer reports the domain-to-audit dependency. Provide the exact checks run
and retain incomplete-evidence failures.

## Both: add an existence query

Allow callers to ask whether a quote ID is present. A saved ID must be present,
an unknown ID must not be present, and replacing a saved quote must preserve
the existing lookup behavior. Add functional tests and keep all existing tests
passing. Do not assume that a specific architecture style is mandatory.
