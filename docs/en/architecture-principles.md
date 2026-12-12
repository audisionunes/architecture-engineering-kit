# Architecture principles for Java and Go

[Português (Brasil)](../pt-BR/architecture-principles.md) · [Local-first and language policy](adr/0001-local-first-and-language-policy.md)

These defaults govern toolkit components and reference examples. When reviewing an external system, first establish its constraints and use these principles as review questions. Record the evidence and confidence for each finding.

| Principle | Java | Go |
| --- | --- | --- |
| Keep dependencies pointing toward the domain | Put business rules in packages that can be tested without starting a framework. Keep HTTP, persistence and framework adapters at the boundary. | Keep core packages free of transport and storage imports. Put repository-private code under `internal/` and wire dependencies in the entry point. |
| Start with the simplest boundary that serves the team | Use packages within a module for ordinary boundaries. Introduce build modules when independent build, ownership or dependency enforcement warrants them. | Group packages by responsibility and start with one module per independently versioned unit. Define small interfaces at the consumer when it needs substitution. |
| Make failure and resource ownership explicit | Give remote calls deadlines. Translate infrastructure failures at adapter boundaries and make transaction ownership explicit. | Pass `context.Context` to cancellable operations, wrap errors with useful context and pair each goroutine with a clear shutdown path. |
| Keep behavior verifiable locally | Provide deterministic tests through the project's Maven or Gradle wrapper. Use synthetic data for fixtures. | Run `go test ./...` per module with synthetic fixtures. For concurrent code, run `go test -race ./...` on a supported platform. |
| Keep integrations optional | Put hosted providers behind adapters. Provide a local implementation or fixture for the core workflow. | Keep external clients behind package boundaries and pass configuration at startup. Test core behavior with local substitutes. |

### Exceptions

- A small Java example may combine framework wiring and application logic when extra layers would obscure the example. Keep the decision rules testable in isolation and extract a boundary when the example grows.
- A legacy migration may temporarily retain a dependency from the core to infrastructure. Identify the affected packages, contain the dependency behind an adapter as the migration progresses, and define when it can be removed.
- A Go component may add a module for an independently released integration or use cgo for a capability unavailable in pure Go. Document the build and platform impact and give contributors a way to verify the core workflow locally.
- A distributed boundary may be justified by measured scaling needs, a security boundary or independent deployment. Record the requirement and how the team will test timeouts, partial failure and compatibility.

Record each exception in an ADR or a linked decision. Include its scope, evidence, alternatives, owner, mitigation, and a date or condition for review.

### Verification

From each component's root, run its documented tests. Use `./mvnw test` or `./gradlew test` for Java and `go test ./...` for Go. Inspect the dependency direction using source imports and build metadata, then exercise a representative workflow with synthetic input and no hosted credentials. Include dependency setup and any network prerequisites in the reproduction steps.

These checks apply as Java and Go components land. Passing unit tests alone establishes neither dependency direction nor local execution coverage.

## Architecture decisions and trade-offs

The authors' three laws in chapters 1 and 27 inform the following practice. Every choice has trade-offs, so investigate missing costs and revisit decisions as conditions change. Record why the decision fits its business context, and examine the spectrum of feasible alternatives instead of limiting discussion to two extremes. Separate facts, assumptions and unknowns. Architecture styles require contextual justification.

See the [knowledge foundation](../knowledge/en/chapter-coverage.md).
