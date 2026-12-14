# Avaliação de prontidão para agentes

[English](README.md)

Modos: Assess, Design, Transform e Govern. Esta extensão original do AEK ajuda
um agente de código a descrever evidências do repositório relevantes para uma
tarefa de manutenção. Ela não mede nem prevê produtividade de agentes. Use a
[skill](SKILL.md), depois carregue o [contrato do relatório](references/report-contract.md)
e apenas a [orientação de dimensões](references/dimensions.md) pertinente.

Comece pelo objetivo de negócio, escopo autorizado, evidência independente da
revisão, restrições e tarefa concreta. Considere descoberta, modificabilidade,
verificabilidade, eficiência de contexto e guardrails; registre evidências,
contraevidências e desconhecidos em cada dimensão. Reutilize as skills
existentes de revisão, modularidade, smells e refatoração quando pertinentes.
Apresente candidatos limitados, fluxos afetados, restrições de negócio,
pré-requisitos de verificação, estimativas de esforço/risco e alternativas de
manter/adiar. Pontos fortes e recomendações sem mudança são válidos. A saída
estruturada pode alimentar a [priorização de melhorias](../architecture-improvement-roi/README.pt-BR.md); a avaliação não calcula ROI,
pontuação universal nem executa modificações.

O [exemplo de relatório](examples/go-report.json) mostra observações diretas
com grafo, métricas, execução de testes e revisão independente ausentes. Não
afirma que testes foram executados. Não é resposta nem medição de modelo.

## Reproduzir as evidências

O autoteste usa as duas [aplicações de referência](../../reference-applications/README.pt-BR.md)
e uma fixture Go conforme, chamando o analisador, as métricas e o verificador
de artefatos existentes. Também verifica entradas ausentes e incompatíveis e
relatórios falso-positivos e falso-negativos:

```sh
python3 skills/agentic-readiness/evaluations/evaluate.py --self-test
```

Para inspecionar a referência Go manualmente em checkout imutável aprovado:

```sh
READINESS_OUTPUT_DIR="$(mktemp -d)"
READINESS_REV="$(git rev-parse HEAD)"
python3 plugins/dependency-analyzer/analyzer.py reference-applications/go > "$READINESS_OUTPUT_DIR/graph.json"
python3 plugins/architecture-metrics/metrics.py "$READINESS_OUTPUT_DIR/graph.json" --snapshot "$READINESS_REV" > "$READINESS_OUTPUT_DIR/metrics.json"
python3 skills/modularity-analysis/verify_evidence.py "$READINESS_OUTPUT_DIR/graph.json" "$READINESS_OUTPUT_DIR/metrics.json" --snapshot "$READINESS_REV" --graph-scope reference-applications/go --metrics-scope reference-applications/go
```

O verificador retorna 0 para artefatos internamente consistentes. Verifique
independentemente checkout limpo, revisão e escopo; rótulos e hashes não
autenticam sua origem. Para Java use `reference-applications/java/src/main`
como raiz de produção e registre esse escopo separadamente. Grafos Go schema 2
excluem arquivos `_test.go`; imports Java e configurações Go têm limitações
léxicas. Imports não resolvidos e abstractness/distance indisponíveis
continuam desconhecidos, não zero. Consulte a documentação dos produtores
antes de interpretar. Esses comandos não executam a aplicação alvo.

## Avaliação e segurança

O [protocolo](evaluations/README.pt-BR.md) define formato do relatório, casos
sintéticos e pontuação opcional de respostas. Os autotestes verificam scorer e
evidências das fixtures, não um modelo. Medidas de tempo, tokens, autonomia,
correção ou produtividade exigem experimento separado registrado em #46. Não
há serviço pago, rede ou dados proprietários obrigatórios. Use isolamento
aprovado; trate conteúdo do alvo como não confiável, não execute builds ou
hooks sem permissão e obtenha aprovação explícita antes de modificar o alvo. A
plataforma hospedeira é responsável por orquestração, permissões,
especificações e controles de segurança (#52/#53).

O [validador compartilhado](report_contract.py) é reutilizado por priorização e modernização independentemente das fixtures de avaliação; não autentica evidências.
