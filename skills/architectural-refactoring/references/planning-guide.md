# Planning guide

[Português (Brasil)](planning-guide.pt-BR.md)

Richards and Ford, *Fundamentals of Software Architecture*, second edition, chapters 3 and 8, discuss modularity and components. Chapter 6 discusses fitness functions and chapter 21 decisions. This skill's approval workflow, plan fields and directional ROI approach are AEK engineering choices.

Begin with a traceable as-is baseline and a proposed target. Compare keeping the current design, a local change and a larger alternative against the actual business outcome. Scope and reversibility matter alongside impact and effort. A local change can be preferable even when it touches more lines.

A reliable baseline records tool and version, source revision and scope, current contracts, tests and missing measurements. A before/after comparison needs equivalent scope, tool versions and counting conventions. Otherwise report the comparison as unavailable. Predicted direction is a hypothesis until measured.

For each step, identify characterization prerequisites, behavior, contract, data and deployment invariants, check commands or planned checks, pass/fail criteria and rollback. A proposed check is not an executed test. Require human authorization for each target modification and separate approval for semantic, schema, API or deployment-boundary changes. Stop on a failed or unverifiable required gate. Use existing tests and checks. The planned fitness harness #39 is not available as an implemented dependency.
