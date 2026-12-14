# Synthetic design verification

Run `python3 -m unittest discover -s skills/architecture-design-workflow/evaluations -p 'test_*.py'`.
The suite validates two synthetic design proposals, traceable fields and
alternatives. It rejects missing constraints, unsupported observed claims,
conflicting dependency rules, invalid JSON and duplicate keys. It checks that
unapproved or modified designs, existing destinations, Git checkouts and
symlinked parents cannot be used for generation. It verifies fixed scaffold
files in temporary directories. These are structural tests, not model trials.

The Go integration test calls the existing analyzer, metrics, policy and
fitness CLIs on the generated synthetic scaffold, explicitly captures a
temporary baseline, and verifies a prohibited dependency returns a violation
while retaining evidence. No production baseline is created.

`verify_scaffolds.py --language java` explicitly generates temporary trusted
synthetic code and runs Java functional and ArchUnit tests. It then deliberately
introduces a functional error and a forbidden dependency, requiring nonzero
exits and the expected diagnostics. `--language go` executes the synthetic Go
tests offline and checks a deliberate functional failure. The Go policy
violation is checked separately by the unit suite. Compilation or tool
failures must not be mistaken for the intended failures.

Use approved isolation. Java dependencies may need approved provisioning;
Go runs with network dependency and toolchain downloads disabled. No target
project is built. The tests do not authenticate external approvals, prove
semantic correctness for all inputs or measure model effectiveness.
