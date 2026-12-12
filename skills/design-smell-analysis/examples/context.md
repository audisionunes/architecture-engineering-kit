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

All records are synthetic. A shared call does not establish actual runtime impact. Preserve behavior and seek counterevidence before proposing a change.
