# Java architecture harness

[Português (Brasil)](README.pt-BR.md)

Modes: Govern, Assess. This synthetic project defaults to Java 17 and demonstrates project-specific ArchUnit checks. See the [Java 17/21/25 compatibility matrix](COMPATIBILITY.md). It complements an adopter's existing tests, CI or agent harness. The host remains responsible for specifications, orchestration, runtime permissions and security. Compatibility with a particular host depends on its extension points and has not been validated.

## Run

Use JDK 17 and Maven 3.9 in an approved isolated environment. The first run requires approved access to Maven Central and downloads dependencies and Maven plugins. Inspect the pinned versions and their transitive dependencies before use. This example has no Maven wrapper or silent update. After the dependencies are present in the local Maven repository, repeat offline.

```sh
mvn -B clean test
mvn -o -B clean test
```

The commands operate on this example directory and write Maven build output under `target/` and dependencies to Maven's configured local repository. The first command requires network on an empty cache. Both must finish successfully. Surefire XML and exit status can be consumed by existing CI. A nonzero exit is a failed verification, including compilation and infrastructure failures. Inspect its diagnostics before classifying an architecture violation.

## What is checked

- The compliant fixture has domain and infrastructure packages. Domain does not depend on infrastructure; infrastructure can depend on domain.
- The boundary-negative fixture makes a domain class depend on infrastructure. Its test checks that ArchUnit reports a violation naming the expected classes.
- The cycle-negative fixture has two packages that depend on each other. Its test checks that ArchUnit reports the expected classes in a cycle.

All fixtures compile before the JUnit tests run. The two negative fixtures are expected to violate their rules, so their tests pass only when the intended violations are reported. Compilation errors and unrelated tool failures fail the build; they do not count as successful negative tests. An empty test suite fails. Rule scope is restricted to the explicit fixture packages. These are examples of project-owned constraints, not universal rules or a requirement to adopt a particular architectural style.

## Adaptation and limits

For an authorized project, define its own scope, packages, exclusions and dependencies, and run its approved build in its existing CI or agent workflow. Do not automatically run builds from untrusted repositories. The enterprise [security gate](../../docs/en/enterprise-adoption-security.md) requires organization-approved isolation and controls.

ArchUnit inspects compiled Java bytecode. It depends on the classes and dependencies available during import and does not prove runtime, reflection, configuration, cross-repository or business behavior. The [Dependency Analyzer](../../plugins/dependency-analyzer/README.md) reports lexical source imports and [Architecture Metrics](../../plugins/architecture-metrics/README.md) reports partial observed package counts. Their scopes and results are distinct.

Chapter 6, “Governance and Fitness Functions”, of Richards and Ford, *Fundamentals of Software Architecture*, second edition, informs the use of automated checks. The fixture rules and test organization are AEK examples. This project does not implement the policy engine, CI quality gate or fitness composition in issues #15, #16 and #39.

## Dependencies

ArchUnit 1.4.1 is published by TNG Technology Consulting under Apache-2.0. JUnit Jupiter 5.10.3 is published by the JUnit project under EPL-2.0. Maven plugins are published by the Apache Maven project. The POM pins these direct versions and Maven clean, resources, compiler and Surefire plugin versions. Maven Central supplies the artifacts and transitive dependencies. The POM does not lock all transitive hashes or attest artifact provenance. Review the resolved dependency tree and repository policy before use.

References: [ArchUnit user guide](https://www.archunit.org/userguide/html/000_Index.html), [ArchUnit releases](https://github.com/TNG/ArchUnit/releases).
