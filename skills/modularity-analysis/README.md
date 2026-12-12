# Modularity Analysis

[Português (Brasil)](README.pt-BR.md)

Modes: Assess, Design. Ask an agent to read [SKILL.md](SKILL.md), provide authorized evidence and describe business constraints. The skill uses existing dependency and metrics artifacts and does not execute target code or change it without approval.

See [guidance](references/modularity-guide.md), [synthetic scenarios](examples/) and the [evaluation protocol](evaluations/README.md). Run `python3 skills/modularity-analysis/evaluations/evaluate.py --self-test` locally with Python 3. The scorer evaluates labeled output properties and does not run a model.

Check artifact links with `python3 skills/modularity-analysis/verify_evidence.py graph.json metrics.json --snapshot REV --graph-scope SCOPE --metrics-scope SCOPE`. A successful check compares labels and artifact links. Independently verify the snapshot, scope records and metric producer. Run helper tests with `python3 -m unittest discover -s skills/modularity-analysis -p 'test_*.py'`.

The helper requires graph and metrics schema 2 with production-only Go scope; schema 1 artifacts are incompatible and must be regenerated. Verify the declared scope independently.
