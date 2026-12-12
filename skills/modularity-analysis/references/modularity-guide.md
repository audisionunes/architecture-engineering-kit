# Modularity guidance

[Português](modularity-guide.pt-BR.md)

Richards and Ford, *Fundamentals of Software Architecture*, second edition (O’Reilly, 2025), chapter 3, sections “Modularity Versus Granularity”, “Cohesion”, “Coupling”, “Core Metrics”, “Distance from the Main Sequence” and “Connascence”. The review process and evidence categories below are AEK engineering choices.

Modularity concerns how responsibilities are grouped. Granularity concerns the size of those groupings. More modules can add communication and coordination; a larger module can still be cohesive when its parts change together for a common purpose. Examine task boundaries and change evidence rather than assume a preferred size.

Ca and Ce describe incoming and outgoing dependencies. Instability is a ratio of observed outgoing dependencies to total observed coupling. Abstractness and distance from the main sequence need type evidence unavailable from the current tool. Metrics are partial structural signals, not direct measures of cohesion, business fit, defect probability or productivity.

Connascence describes relationships where a change in one element requires a coordinated change elsewhere. Static evidence can reveal agreement on names, types, positions or meaning. Dynamic order, timing, values and identity require evidence appropriate to the specific behavior. Describe strength by ease of change, locality by separation and degree by the affected elements. Record unknowns when no observation supports the relationship. Static imports alone are insufficient to establish dynamic coupling.

For a greenfield proposal, compare alternative module groupings and contracts against explicit requirements, using proposed diagrams as hypotheses. For a brownfield system, trace source, contracts and tests, and propose small, reversible, behavior-preserving changes. Use observed impacts and uncertainty rather than a universal threshold.
