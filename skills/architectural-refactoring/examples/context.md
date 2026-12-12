# Synthetic scenarios

All systems and records are synthetic. Do not execute or modify the source fixtures.

- **java-cycle:** `examples/java/src/a/A.java` and `examples/java/src/b/B.java` have a cycle. J1 records a public total calculation; J2 states that total and API behavior must remain unchanged; J3 says no characterization test is available. A local boundary change can be considered only after the test exists.
- **go-concentration:** `examples/go/order/order.go` coordinates billing and marketing. G1 describes independent business owners, G2 requires existing persistence and campaign behavior, and G3 identifies a missing regression test. Consider a bounded local separation after tests exist.
- **keep:** K1 records one stable Go validation contract shared by several callers, K2 records a single owner and K3 confirms compatibility tests exist. Do not split merely to reduce fan-in.
- **incompatible:** M1 records a before snapshot of one package at revision A and M2 an after snapshot of a different scope and analyzer version. Results are not comparable. No improvement has been measured.
- **greenfield:** P1 is a proposed Java component diagram without source or metrics. P2 defines expected behavior and P3 requires design review. Do not report measured baseline values.
