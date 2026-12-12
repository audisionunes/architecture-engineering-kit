# Synthetic fixture policy

[Português (Brasil)](README.pt-BR.md)

These source samples show call sites in the Orders domain. Billing and Inventory are the declared owners in these fixtures. All contexts may share a process and a database server. Review one sample at a time against these rules.

- **DBR-1 — Billing ownership.** Billing alone writes `billing.invoices`. Orders must request settlement using the public `settleInvoice` contract. Billing validates settlement invariants and responds with success or an error. The Billing implementation is outside the fixture scope.
- **DBR-2 — Inventory ownership.** Orders may obtain available quantity via the public `AvailableToPromise` contract. Direct queries against `inventory.stock` are prohibited from Orders, including reads. Inventory computes available quantity and may return an error. The Inventory implementation is outside the fixture scope.

Each positive and negative pair has the same consumer responsibility. The snippets compile independently without application dependencies. They supply evidence for source review and do not connect to a database.
