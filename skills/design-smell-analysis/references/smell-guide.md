# Design smell evidence guide

[Português](smell-guide.pt-BR.md)

Chapter 3 of Richards and Ford, *Fundamentals of Software Architecture*, second edition, discusses modularity, cohesion and coupling. The following smell categories, SOLID prompts and evidence criteria are AEK heuristics, rather than a claim that the book supplies this catalog. Use Architecture Review and Modularity Analysis for their respective evidence and provenance procedures.

| Candidate | Supporting evidence and applicability | Counterevidence and limitations |
| --- | --- | --- |
| God Class or concentrated responsibilities | Trace unrelated business decisions, owners and change reasons within one class, package or function group. Applicable to Java and Go. | Size alone is insufficient. Cohesive algorithms, protocol dispatchers and generated code may be justified. |
| Feature Envy | A routine repeatedly coordinates another module's data and behavior while its own responsibility is unclear. Follow call sites and ownership. | Public orchestration, adapters and deliberate read models can be appropriate. Access counts alone prove little. |
| Shotgun Surgery | Changes to one requirement repeatedly touch many distinct modules. Inspect actual change history and causality. | A single commit or import count cannot establish repeated changes. Mark a suspected pattern as a hypothesis. |
| Long Method | Distinct decisions or steps are hard to verify independently and tests show friction. Trace control flow and purpose. | A long cohesive algorithm, generated routine or sequential protocol may be clearer intact. No fixed line threshold. |
| Inappropriate abstraction | Indirection obscures ownership, adds unused variation or creates repeated coordination without a concrete need. Inspect callers and alternatives. | A small interface at a Go consumer boundary or Java adapter can express a real contract. |
| SOLID-related concern | Relate a specific responsibility, substitution or dependency concern to an actual requirement and call path. | SOLID is contextual. Do not mandate inheritance or interfaces in Go or infer a violation from naming. |

Report static observations separately from runtime behavior. A test may demonstrate a behavior only under its exercised conditions. A high fan-in shared validator can be intentional and does not by itself imply a smell. Preserve useful designs when evidence is incomplete.
