# Fixture context

Review each scope independently. Source paths below are relative to the skill directory.

- J1 — `examples/java-good/src/checkout/Checkout.java` expresses one documented total calculation. This deliberately simple operation belongs together.
- J2 — `examples/java-bad/src/checkout/Checkout.java` invokes billing persistence and marketing scheduling.
- J3 — For this synthetic case, business ownership records assign these activities to different teams with independent change reasons.
- G1 — `examples/go-good/validate/validate.go` expresses a single documented invariant. A small Go function is not evidence of an inappropriate abstraction.
- G2 — `examples/go-bad/checkout/checkout.go` invokes billing persistence and marketing scheduling.
- G3 — For this synthetic case, ownership records assign these activities to different teams with independent change reasons.
- H1 — The Java candidate has several collaborators. No change history is provided, so repeated change propagation is unknown.
- P1 — The Go example is a proposed design only. No implementation history or runtime behavior is provided.

- E1 — `examples/java-envy-positive/Fixture.java`. The calculator repeatedly uses order details and pricing rules belong to the order.
- E2 — `examples/java-envy-negative/Fixture.java`. The calculator calls an order-owned public operation.
- S1 — `examples/go-shotgun-positive/fixture.go`. Three independent synthetic policy changes each required changes in four modules; records are in the fixture.
- S2 — `examples/go-shotgun-negative/fixture.go`. One change touched four modules and no further history exists; recurrence is unknown.
- L1 — `examples/java-long-positive/Fixture.java`. The method combines validation, tax, persistence and notification decisions. Synthetic ownership records assign these concerns to separate teams and reviewers report difficulty testing them independently.
- L2 — `examples/java-long-negative/Fixture.java`. The loop implements one cohesive calculation; length alone is insufficient.
- A1 — `examples/go-abstraction-positive/fixture.go`. The wrapper only forwards the call and the fixture documents no other behavior or planned implementation.
- A2 — `examples/go-abstraction-negative/fixture.go`. The consumer-owned interface represents a needed contract for documented independent providers.
- O1 — `examples/java-solid-positive/Fixture.java`. The requirement calls for test and production provider substitution, but the service directly constructs one vendor.
- O2 — `examples/java-solid-negative/Fixture.java`. The interface meets the explicit provider-substitution requirement; additional layers are unnecessary.

All records are synthetic. A shared call does not establish actual runtime impact. Preserve behavior and seek counterevidence before proposing a change.
