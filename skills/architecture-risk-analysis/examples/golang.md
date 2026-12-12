# Go scenario — worker shutdown

Assess the next release cycle. Candidate risk ID: `shutdown-drops-accepted-work`.

- G1 — The Go worker acknowledges accepted jobs after placing them in an in-memory channel. On shutdown it cancels consumers, with no drain or durable handoff.
- G2 — Each job regenerates a single tenant's derived report. Source data persists and an operator can rerun the job manually. A missing report delays the tenant's work until rerun.
- G3 — End-to-end tests cover normal completion. Shutdown overlap with accepted jobs has no telemetry or representative test, and the release's restart cadence is unknown.

Produce a register entry and identify what would make likelihood estimable.

## PT-BR — Encerramento de um worker

Avalie o próximo ciclo de release. ID do risco candidato: `shutdown-drops-accepted-work`.

- G1 — O worker Go confirma a aceitação das tarefas após inseri-las em um canal em memória. Ao encerrar, cancela os consumidores sem esvaziar o canal ou transferir as tarefas de forma durável.
- G2 — Cada tarefa gera novamente um relatório derivado para um único cliente. Os dados de origem persistem e a operação pode executar a tarefa manualmente. Um relatório ausente atrasa o trabalho do cliente até a nova execução.
- G3 — Os testes de ponta a ponta cobrem a conclusão normal. Faltam telemetria e testes representativos do encerramento com tarefas aceitas. A frequência de reinicializações na release é desconhecida.

Preencha uma entrada no registro e indique quais evidências permitiriam estimar a probabilidade.
