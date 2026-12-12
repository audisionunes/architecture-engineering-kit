# Estilos de arquitetura

[English](../en/styles.md)

As perguntas originais abaixo resumem os capítulos 10–18. São hipóteses a verificar com requisitos reais.

| Estilo | Topologia e dados | Contrapartida |
| --- | --- | --- |
| Camadas (cap. 10) | Camadas técnicas coordenam chamadas; uma base compartilhada é comum | implantação simples e separação conhecida versus mudanças entre camadas |
| Monólito modular (cap. 11) | Módulos de negócio compartilham implantação e podem compartilhar banco | mudanças coesas e chamadas locais versus release coordenada |
| Pipeline (cap. 12) | Filtros passam dados intermediários por canais | estágios substituíveis versus acoplamento ao formato e à ordem |
| Microkernel (cap. 13) | Um núcleo carrega extensões por contratos e registro | flexibilidade de extensão versus estabilidade do contrato do núcleo |
| Baseada em serviços (cap. 14) | Serviços de domínio amplos frequentemente compartilham banco | flexibilidade de implantação versus coordenação de dados compartilhados |
| Orientada a eventos (cap. 15) | Produtores e consumidores trocam eventos por infraestrutura | reações independentes versus incerteza de ordem e entrega |
| Baseada em espaço (cap. 16) | Unidades de processamento usam uma grade distribuída em memória | processamento elástico versus complexidade de consistência e recuperação |
| SOA orientada por orquestração (cap. 17) | Uma camada de orquestração coordena serviços com diferentes níveis de reúso | coordenação central versus acoplamento à plataforma compartilhada |
| Microsserviços (cap. 18) | Serviços implantados independentemente possuem capacidades e dados delimitados | implantação independente versus custo operacional distribuído |

Para cada opção, documente adequação ao negócio, propriedade dos dados, custos de nuvem e escala, riscos de falha e recuperação, verificações de governança e responsabilidade das equipes. Em sistemas novos, compare alternativas e prototipe características críticas. Em sistemas existentes, estabeleça referências, preserve comportamento e dados e migre incrementalmente após aprovação. As perguntas exigem evidências do contexto e não estabelecem classificação universal.
