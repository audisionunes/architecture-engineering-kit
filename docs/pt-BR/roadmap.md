# Roadmap

[English](../../ROADMAP.md)

Marcos planejados, sem compromisso de datas.

| Marco | Escopo | Critério de conclusão |
|---|---|---|
| v0.1.0 | Fundação, políticas, CI e backlog | PR revisado, CI aprovado, configurações de segurança verificadas |
| v0.2.0 | Cinco skills de arquitetura | Exemplos e avaliações reproduzíveis |
| v0.3.0 | Harnesses Java, Go, contratos e políticas | Fixtures válidas e inválidas demonstram validação |
| v0.4.0 | Plugins de análise e documentação | Ferramentas de leitura com esquemas e testes |
| v1.0.0 | Agentes, revisão de PR, exemplos e distribuição | Exemplos ponta a ponta e checklist de release |

Acompanhe as [issues](https://github.com/audisionunes/architecture-engineering-kit/issues).

A evolução contempla Design, Assess, Transform e Govern. [AEK-031](https://github.com/audisionunes/architecture-engineering-kit/issues/41) trata do fluxo de design e [AEK-030](https://github.com/audisionunes/architecture-engineering-kit/issues/40), da modernização. Os cenários de aceitação do produto estão planejados.

## Prioridades do produto e MVP

A primeira versão utilizável ajuda um agente a avaliar repositórios legados sintéticos Java e Go e produzir um backlog de melhorias fundamentado em evidências e ordenado pelo retorno esperado. Inclui métricas determinísticas quando disponíveis, planos incrementais com verificação e rollback, funções de adequação contra regressões e benchmarks iniciais reproduzíveis de produtividade com agentes. O design de novas aplicações reutiliza o mesmo conhecimento e capacidades. Consulte os [cenários de aceitação](lifecycle-acceptance.md).

### P0 — Valor central de engenharia

| Capacidade | Valor e dependências |
| --- | --- |
| Análise de características arquiteturais | Relaciona objetivos de negócio a características priorizadas e verificáveis. Definir o escopo no [fluxo de design #41](https://github.com/audisionunes/architecture-engineering-kit/issues/41) para evitar duplicação. |
| Análise de modularidade [#36](https://github.com/audisionunes/architecture-engineering-kit/issues/36) | Interpreta coesão, acoplamento e granularidade com evidências de grafos e métricas. |
| Analisador de dependências [#17](https://github.com/audisionunes/architecture-engineering-kit/issues/17) | Produz grafos reproduzíveis para análise de fronteiras e ciclos. |
| Métricas de arquitetura [#18](https://github.com/audisionunes/architecture-engineering-kit/issues/18) | Fornecem medições reproduzíveis e delimitadas para comparação. |
| Design de componentes | Relaciona responsabilidades e dependências a componentes candidatos. Definir o escopo em [#41](https://github.com/audisionunes/architecture-engineering-kit/issues/41). |
| Análise de problemas de design [#37](https://github.com/audisionunes/architecture-engineering-kit/issues/37) | Transforma sinais estruturais observados em propostas revisáveis. |
| Refatoração arquitetural [#38](https://github.com/audisionunes/architecture-engineering-kit/issues/38) | Converte achados em planos incrementais e reversíveis. |
| Harness de adequação arquitetural [#39](https://github.com/audisionunes/architecture-engineering-kit/issues/39) | Detecta novas violações com políticas e referências explícitas. |

### P1 — Fluxos integrados e produtividade

| Capacidade | Valor |
| --- | --- |
| Prontidão para agentes [#44](https://github.com/audisionunes/architecture-engineering-kit/issues/44) | Expõe evidências do repositório que afetam o trabalho do agente. Começar com avaliação limitada e evidências disponíveis. |
| ROI de melhorias [#45](https://github.com/audisionunes/architecture-engineering-kit/issues/45) | Ordena melhorias por estimativas direcionais transparentes. Iniciar uma versão mínima antes da conclusão de toda a modernização. |
| Fluxo de design [#41](https://github.com/audisionunes/architecture-engineering-kit/issues/41) | Combina requisitos, decisões e verificações reutilizáveis para novos sistemas. |
| Fluxo de modernização [#40](https://github.com/audisionunes/architecture-engineering-kit/issues/40) | Combina avaliação, planos e evidências de regressão em sistemas existentes. |
| Benchmark de produtividade [#46](https://github.com/audisionunes/architecture-engineering-kit/issues/46) | Compara tarefas equivalentes repetidas com condições e incertezas registradas. |

### Sequência e método de decisão

1. Preparar casos sintéticos Java e Go [#27](https://github.com/audisionunes/architecture-engineering-kit/issues/27), revisão inicial e avaliações mínimas de prontidão e ROI com evidências fornecidas e lacunas explícitas. As issues [#44](https://github.com/audisionunes/architecture-engineering-kit/issues/44) e [#45](https://github.com/audisionunes/architecture-engineering-kit/issues/45) declaram dependências mais amplas. A versão inicial usa entradas disponíveis sem afirmar que essas dependências estão completas.
2. Construir grafos e métricas delimitadas, depois análises de modularidade e problemas de design. Acrescentar características e design de componentes por meio de #41.
3. Acrescentar planos de refatoração e compor os harnesses Java e Go, mecanismo de políticas e controles de CI existentes no harness de adequação.
4. Integrar fluxos de modernização e design e executar o benchmark com tarefas reproduzíveis e fatores de confusão registrados. Referências anteriores podem usar tarefas sintéticas limitadas quando disponíveis.

Use **(impacto × frequência × confiança) / esforço** como apoio à decisão. Na ausência de medições, registre estimativas ordinais baixa, média e alta com justificativas, sem interpretar seus produtos como valores precisos. Considere produtividade humana e de agentes, manutenção, risco, reversibilidade e dependências. Segurança, restrições de negócio e pré-requisitos prevalecem sobre a pontuação. Não invente retorno financeiro ou produtividade medida.

P2 inclui estilos avançados, padrões distribuídos, quanta, topologias de dados, nuvem e análise avançada de riscos. Antecipe um item quando um caso concreto ou dependência exigir. P3 inclui liderança, negociação, topologia avançada de equipes e desenvolvimento de carreira, adiados até atenderem uma necessidade imediata. As skills existentes de risco e fronteiras continuam disponíveis.

Esta priorização é uma estratégia do AEK. Utiliza os capítulos 3–6 e 8 da segunda edição para modularidade, características, medição e componentes, e os capítulos 2, 19, 21 e 27 para pensamento, escolha de estilo, decisões e contrapartidas. A ordem de prioridade e afirmações quantitativas não são atribuídas aos autores. As avaliações existentes usam casos sintéticos. Eficácia de modelos e produtividade continuam sem medição até que experimentos sejam registrados.

A [base de conhecimento](../knowledge/pt-BR/chapter-coverage.md) relaciona conceitos a capacidades e avaliações planejadas. Consulte as [lacunas](../knowledge/pt-BR/gaps.md) e as [perguntas sobre estilos](../knowledge/pt-BR/styles.md).

Architecture Metrics fornece contagens iniciais de acoplamento observado e instabilidade por pacote a partir do analisador de dependências. Métricas de tipos e componentes permanecem indisponíveis. Consulte o [guia de métricas](../../plugins/architecture-metrics/README.pt-BR.md).

A skill de análise de modularidade avalia estruturas existentes e propostas com base em evidências. Consulte [uso e limites](../../skills/modularity-analysis/README.pt-BR.md).

A análise de problemas de design oferece triagem baseada em evidências com fixtures sintéticas Java e Go. Consulte [uso e limites](../../skills/design-smell-analysis/README.pt-BR.md).

A skill de refatoração arquitetural fornece planejamento para melhorias delimitadas e aprovadas. Consulte [uso e limites](../../skills/architectural-refactoring/README.pt-BR.md).

A [avaliação inicial de prontidão para agentes](../../skills/agentic-readiness/README.pt-BR.md) usa evidências fornecidas e desconhecidos explícitos; o scorer verifica fixtures, não eficácia de modelos. A [priorização inicial de melhorias](../../skills/architecture-improvement-roi/README.pt-BR.md) usa estimativas ordinais fornecidas e restrições explícitas; não mede ROI financeiro. O benchmarking permanece separado.

O [fluxo inicial de design de arquitetura](../../skills/architecture-design-workflow/README.pt-BR.md) integra características e design de componentes, com scaffolds sintéticos explicitamente aprovados. O fluxo de modernização permanece uma capacidade separada.

O [fluxo inicial de modernização](../../skills/architecture-modernization-workflow/README.pt-BR.md) compõe evidências de leitura e verificações sintéticas aprovadas de antes e depois. Execução em produção e eficácia de modelos permanecem controladas separadamente e não comprovadas.

O [harness inicial de avaliação de skills](../../harnesses/skill-evaluation/README.pt-BR.md) oferece tarefas sintéticas isoladas e comparações avaliadas por revisores. Não executa modelos nem comprova eficácia; o experimento mais amplo de produtividade permanece na #46.

O [pré-requisito aprovado de compatibilidade Java 25](../../harnesses/java-architecture/COMPATIBILITY.pt-BR.md) valida código e bytecode reais de Java 17/21/25 antes dos experimentos de benchmark e distribuição. Ele não comprova compatibilidade com produção ou plataformas hospedeiras.
