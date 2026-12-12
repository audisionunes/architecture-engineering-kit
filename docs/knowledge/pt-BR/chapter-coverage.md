# Cobertura dos capítulos e registro de conceitos

[English](../en/chapter-coverage.md)

Mark Richards e Neal Ford, *Fundamentals of Software Architecture*, segunda edição, O’Reilly, março de 2025, ISBN 978-1-098-17551-1. Os títulos e seções identificam a fonte. As aplicações e prioridades abaixo são interpretações originais do AEK. Os modos indicam uso pretendido e as avaliações propostas não são resultados experimentais. “Existente” indica que a skill existe, com cobertura parcial possível do capítulo.

| Capítulo e seção | Aplicação | Capacidade | Modos | Estado | Avaliação proposta |
| --- | --- | --- | --- | --- | --- |
| 1. Introduction — Laws of Software Architecture | contrapartidas e contexto | trade-offs and context | #8 | undefined | existing |
| 2. Architectural Thinking — Analyzing Trade-Offs | comparar opções | compare options | #8 | undefined | existing |
| 3. Modularity — Measuring Modularity | acoplamento e coesão | coupling and cohesion | #36, #18 | undefined | planned |
| 4. Architectural Characteristics Defined — Architectural Characteristics and System Design | definir objetivos de qualidade | define quality goals | #41 | undefined | planned |
| 5. Identifying Architectural Characteristics — Extracting Architectural Characteristics from Domain Concerns | priorizar objetivos de qualidade | prioritize quality goals | #41 | undefined | planned |
| 6. Measuring and Governing Architecture Characteristics — Governance and Fitness Functions | verificar restrições | enforce measurable constraints | #39, #16 | undefined | planned |
| 7. The Scope of Architectural Characteristics — Architectural Quanta and Granularity | identificar fronteiras de implantação | identify deployment and coupling boundaries | #20, #41 | undefined | gap |
| 8. Component-Based Thinking — Creating a Logical Architecture | atribuir responsabilidades | assign responsibilities | #41 | undefined | planned |
| 9. Foundations — Architecture Partitioning | comparar particionamento | compare partitioning and communication | #41 | undefined | planned |
| 10. Layered Architecture Style — Topology | avaliar camadas | select layering | #41 | undefined | gap |
| 11. The Modular Monolith Architecture Style — Topology | avaliar fronteiras de módulos | select module boundaries | #41, #36 | undefined | gap |
| 12. Pipeline Architecture Style — Topology | avaliar processamento em estágios | select staged processing | #41 | undefined | gap |
| 13. Microkernel Architecture Style — Contracts | projetar contratos de extensão | design extension contracts | #41 | undefined | gap |
| 14. Service-Based Architecture Style — Data Topologies | avaliar serviços e dados | assess shared data and services | #41, #11 | undefined | gap |
| 15. Event-Driven Architecture Style — Preventing Data Loss | avaliar entrega de eventos | assess event delivery | #11 | undefined | planned |
| 16. Space-Based Architecture Style — Data Synchronization and Consistency | avaliar consistência | assess consistency | #41 | undefined | gap |
| 17. Orchestration-Driven Service-Oriented Architecture — Reuse…and Coupling | avaliar orquestração | assess orchestration | #41, #11 | undefined | gap |
| 18. Microservices Architecture — Data Isolation | avaliar propriedade dos serviços | assess service ownership | #10, #41 | undefined | partial |
| 19. Choosing the Appropriate Architecture Style — Decision Criteria | comparar estilos | compare styles | #8, #41 | undefined | partial |
| 20. Architectural Patterns — Communication | comparar padrões de integração | compare integration patterns | #11, #41 | undefined | gap |
| 21. Architectural Decisions — The Last Responsible Moment | registrar e rever decisões | record and revisit decisions | #8 | undefined | existing |
| 22. Analyzing Architecture Risk — Risk Assessments | avaliar impacto e incerteza | assess impact and uncertainty | #9 | undefined | existing |
| 23. Diagramming Architecture — Diagramming | representar topologia verificada | represent verified topology | #21 | undefined | planned |
| 24. Making Teams Effective — Making Teams Effective | alinhar colaboração e arquitetura | align collaboration and architecture | #41 | undefined | gap |
| 25. Negotiation and Leadership Skills — Negotiation and Leadership Skills | comunicar contrapartidas | communicate trade-offs | gap | undefined | gap |
| 26. Architectural Intersections — Architecture and Implementation | relacionar arquitetura e implementação | connect architecture to implementation | #7, #40 | undefined | partial |
| 27. The Laws of Software Architecture, Revisited — First Law: Everything in Software Architecture Is a Trade-Off | reavaliar contrapartidas | revisit trade-offs | #8 | undefined | partial |

P0 concentra-se nos capítulos 3–6 e 8. Os capítulos 2, 19, 21 e 27 apoiam decisões ao longo do ciclo. Essa prioridade é estratégia do AEK e não uma conclusão quantitativa dos autores. Prontidão de agentes, produtividade e ROI são extensões do AEK que exigem evidência independente. O código estático não comprova comportamento em execução nem efetividade de equipes.
