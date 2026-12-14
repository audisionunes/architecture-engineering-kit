# Cobertura dos capítulos e registro de conceitos

[English](../en/chapter-coverage.md)

Mark Richards e Neal Ford, *Fundamentals of Software Architecture*, segunda edição, O’Reilly, março de 2025, ISBN 978-1-098-17551-1. Os títulos e seções identificam a fonte. As aplicações e prioridades abaixo são interpretações originais do AEK. Os modos indicam uso pretendido e as avaliações propostas não são resultados experimentais. “Existente” indica que a skill existe, com cobertura parcial possível do capítulo.

| Capítulo e seção | Aplicação | Capacidade | Modos | Estado | Avaliação proposta |
| --- | --- | --- | --- | --- | --- |
| 1. Introduction — Laws of Software Architecture | contrapartidas e contexto | #8 | Design, Assess, Transform, Govern | existente | decision fixtures |
| 2. Architectural Thinking — Analyzing Trade-Offs | comparar opções | #8 | Design, Assess | existente | decision fixtures |
| 3. Modularity — Measuring Modularity | acoplamento e coesão | #36, #18 | Assess, Transform | parcial | fixtures sintéticas de grafos de pacotes |
| 4. Architectural Characteristics Defined — Architectural Characteristics and System Design | definir objetivos de qualidade | #41 | Design, Assess | orientação inicial | requirements scenarios |
| 5. Identifying Architectural Characteristics — Extracting Architectural Characteristics from Domain Concerns | priorizar objetivos de qualidade | #41 | Design | orientação inicial | requirements scenarios |
| 6. Measuring and Governing Architecture Characteristics — Governance and Fitness Functions | verificar restrições | #39, #16 | Assess, Govern | fitness e gates sintéticos implementados | [checks Go e referência Java](../../../harnesses/architecture-fitness/README.pt-BR.md) |
| 7. The Scope of Architectural Characteristics — Architectural Quanta and Granularity | identificar fronteiras de implantação | #20, #41 | Design, Assess | lacuna | synthetic topology cases |
| 8. Component-Based Thinking — Creating a Logical Architecture | atribuir responsabilidades | #41 | Design, Transform | orientação inicial | synthetic component cases |
| 9. Foundations — Architecture Partitioning | comparar particionamento | #41 | Design | planejado | style comparison cases |
| 10. Layered Architecture Style — Topology | avaliar camadas | #41 | Design, Transform | lacuna | trade-off scenarios |
| 11. The Modular Monolith Architecture Style — Topology | avaliar fronteiras de módulos | #41, #36 | Design, Transform | lacuna | trade-off scenarios |
| 12. Pipeline Architecture Style — Topology | avaliar processamento em estágios | #41 | Design, Transform | lacuna | trade-off scenarios |
| 13. Microkernel Architecture Style — Contracts | projetar contratos de extensão | #41 | Design, Transform | lacuna | contract scenarios |
| 14. Service-Based Architecture Style — Data Topologies | avaliar serviços e dados | #41, #11 | Design, Assess | lacuna | integration scenarios |
| 15. Event-Driven Architecture Style — Preventing Data Loss | avaliar entrega de eventos | #11 | Design, Assess | planejado | failure scenarios |
| 16. Space-Based Architecture Style — Data Synchronization and Consistency | avaliar consistência | #41 | Design, Assess | lacuna | consistency scenarios |
| 17. Orchestration-Driven Service-Oriented Architecture — Reuse…and Coupling | avaliar orquestração | #41, #11 | Design, Assess | lacuna | integration scenarios |
| 18. Microservices Architecture — Data Isolation | avaliar propriedade dos serviços | #10, #41 | Design, Assess | parcial | boundary fixtures |
| 19. Choosing the Appropriate Architecture Style — Decision Criteria | comparar estilos | #8, #41 | Design | parcial | decision scenarios |
| 20. Architectural Patterns — Communication | comparar padrões de integração | #11, #41 | Design, Assess | lacuna | contract scenarios |
| 21. Architectural Decisions — Architectural Decision Antipatterns | registrar e rever decisões | #8 | Design, Transform | existente | decision fixtures |
| 22. Analyzing Architecture Risk — Risk Assessments | avaliar impacto e incerteza | #9 | Assess, Design | existente | risk fixtures |
| 23. Diagramming Architecture — Diagramming | representar topologia verificada | #21 | Assess | planejado | deterministic diagram fixtures |
| 24. Making Teams Effective — Collaboration | alinhar colaboração e arquitetura | #41 | Design | lacuna | facilitated scenario |
| 25. Negotiation and Leadership Skills — Negotiation and Facilitation | comunicar contrapartidas | gap | Design | lacuna | human-reviewed scenarios |
| 26. Architectural Intersections — Architecture and Implementation | relacionar arquitetura e implementação | #7, #40 | Assess, Transform | parcial | review and modernization fixtures |
| 27. The Laws of Software Architecture, Revisited — First Law: Everything in Software Architecture Is a Trade-Off | reavaliar contrapartidas | #8 | Design, Assess, Transform | parcial | decision scenarios |

P0 concentra-se nos capítulos 3–6 e 8. Os capítulos 2, 19, 21 e 27 apoiam decisões ao longo do ciclo. Essa prioridade é estratégia do AEK e não uma conclusão quantitativa dos autores. Prontidão de agentes, produtividade e ROI são extensões do AEK que exigem evidência independente. O código estático não comprova comportamento em execução nem efetividade de equipes.

Os títulos das seções acima foram localizados no texto extraído dos respectivos capítulos. A extração pode omitir ou distorcer caracteres, e essa verificação não substitui uma leitura completa. Consulte as [propostas para o backlog](backlog-proposals.md).

A análise de modularidade (#36) aplica o capítulo 3 como guia de revisão. Seu avaliador sintético verifica rótulos dos cenários, sem medir eficácia de modelos.

A análise de problemas de design (#37) usa conceitos de modularidade do capítulo 3. Sua taxonomia e avaliação são heurísticas do AEK; a eficácia de modelos não foi medida.

A refatoração arquitetural (#38) aplica conceitos de modularidade, componentes e fitness a planos propostos. O fluxo de aprovação e rollback é escolha do AEK, sem eficácia de modelo medida.

O [fluxo de design](../../../skills/architecture-design-workflow/README.pt-BR.md) integra orientações iniciais sobre características e componentes; testes sintéticos de estrutura não demonstram eficácia de modelos.
