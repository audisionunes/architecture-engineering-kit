# Review guide

## Java

Inspect package/module boundaries, imports, dependency injection, public APIs, Maven/Gradle manifests and transaction boundaries. A framework dependency in a domain package is a violation only if a relevant rule prohibits it. Prefer examining the actual dependency direction rather than relying on names. When available, consult existing ArchUnit results; do not invent them.

## Go

Inspect package imports, module manifests, internal package boundaries, interface ownership and context propagation. An interface may be appropriate at the consumer boundary but is not mandatory. Go prevents package import cycles at compilation; do not report a cycle without evidence. Check errors, timeout and cancellation behavior when relevant to architecture.

## Evidence

Cite an exact path and lines or a stable symbol when line numbers cannot be established. Distinguish a direct observed import from inferred runtime impact. Review the policy and any exceptions before reporting. Use synthetic fixtures only in public examples.

## Further reading

Mark Richards and Neal Ford, *Fundamentals of Software Architecture* (O'Reilly, 2020): modularity, architecture characteristics, fitness functions, components, architecture decisions. The review procedure is original guidance, not copied text.
