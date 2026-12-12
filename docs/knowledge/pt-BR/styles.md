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

## Considerações para design e migração

As considerações a seguir são orientações originais do AEK. Avalie a adequação às restrições de negócio e teste os benefícios esperados de cada opção.

### Camadas

Escale implantações conforme os gargalos observados; valide a direção das camadas e alterações que atravessam várias delas. Equipes podem assumir capacidades entre camadas com regras comuns para fronteiras. Comece com poucas camadas e extraia ou consolide conforme o atrito de mudança medido.

### Monólito modular

Escale o processo inteiro quando necessário. Aplique regras de APIs e propriedade de dados mesmo em banco compartilhado. Equipes podem assumir módulos e coordenar releases comuns. Na migração, isole o módulo por uma API antes de alterar fronteiras de implantação.

### Pipeline

Dimensione computação e buffers por estágio e meça contrapressão. Governe esquemas, ordem, tratamento de erros e reprocessamento. Equipes podem assumir estágios com coordenação de contratos. Migre uma transformação por vez com testes equivalentes de entrada e saída.

### Microkernel

Separe as premissas de implantação do núcleo e dos plugins e avalie custos de isolamento na nuvem. Governe contratos, compatibilidade e contenção de falhas. Uma equipe de plataforma pode assumir o núcleo e equipes de produto os plugins. Extraia um ponto de extensão estável antes de mover comportamento existente.

### Baseada em serviços

Considere implantação dos serviços e contenção no banco compartilhado ao dimensionar a nuvem. Governe propriedade do esquema e consultas entre serviços. Equipes podem assumir serviços amplos e coordenar mudanças nos dados compartilhados. Extraia um serviço incrementalmente e preserve testes de contrato dos consumidores.

### Orientada a eventos

Planeje capacidade, retenção e recuperação do broker na nuvem. Governe esquemas, duplicatas, premissas de entrega e observabilidade. Equipes produtoras e consumidoras coordenam contratos. Introduza eventos ao lado dos fluxos existentes e reconcilie resultados antes de transferir o tráfego.

### Baseada em espaço

Planeje memória, replicação e recuperação entre zonas de falha. Governe consistência, persistência e testes de restauração. Equipes precisam dividir a responsabilidade pela operação da grade. Antes da migração, teste volume e falhas com cargas sintéticas representativas.

### SOA orientada por orquestração

Meça disponibilidade e custos de escala da orquestração na nuvem. Governe contratos de serviços compartilhados, mudanças na orquestração e recuperação de falhas. Equipes coordenam a responsabilidade pela camada de orquestração e serviços reutilizados. Migre um processo com testes de contrato e rollback.

### Microsserviços

Planeje infraestrutura por serviço, telemetria e falhas de rede. Governe contratos e propriedade de dados, considerando os custos de transações distribuídas. Equipes precisam assumir a operação dos serviços e acordos de integração. Extraia uma capacidade após testes de referência, contratos e migração de dados.
