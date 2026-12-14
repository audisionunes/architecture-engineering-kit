# Synthetic greenfield brief

A small local workflow needs to normalize a title, then save and retrieve it
by ID in memory. Trim surrounding ASCII spaces, tabs, carriage returns and
newlines; accept 1–40 printable ASCII characters afterward and reject invalid
input. Support Java 17 and Go
without a mandatory external service. The example does not define production
volume, persistence, concurrency or Unicode equivalence. Those are unknown,
not implicit requirements. This brief is synthetic and independent of the
reference applications' future benchmark tasks.
