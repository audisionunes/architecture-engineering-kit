# Guia de fronteiras de domínio

[English](boundary-guide.md)

| Área | Evidências e perguntas de revisão |
| --- | --- |
| Contextos delimitados | Onde cada termo ou invariante de negócio mantém um significado consistente? Compare fluxos, decisões e responsabilidades. Trate diferenças de significado como indícios e verifique se o projeto declara a fronteira. |
| Direção das dependências | Rastreie referências do consumidor ao provedor, incluindo imports, descritores de módulo e vínculos de injeção em Java, ou imports, pacotes `internal` e interfaces do consumidor em Go. Consulte as dependências autorizadas antes de classificar a direção como inválida. |
| Acoplamento entre domínios | Procure o uso de modelos privados, ciclos, releases interdependentes e migrações coordenadas. Explique quais mudanças se propagam pela fronteira e por qual dependência. |
| Propriedade dos dados | Identifique quem responde por cada invariante e quais componentes têm autorização para gravar, ler, migrar e publicar os dados. Inspecione mapeamentos de repositórios Java, consultas Go e responsáveis pelas migrações. Verifique projeções e permissões de leitura antes de apontar uma violação. |
| Contratos de integração | Localize a interface, API ou esquema de evento aprovado e identifique produtor e consumidores. Verifique compatibilidade, tratamento de erros, prazos e novas tentativas conforme o contrato e as garantias reais de entrega. |

Contextos delimitados podem existir dentro de um processo ou abranger vários componentes. Use conceitos de DDD como perguntas quando ajudarem a análise. Uma violação exige evidências de descumprimento de uma restrição do projeto. Uma nova fronteira precisa de justificativa própria. Prefira um contrato público existente ou uma fronteira entre módulos quando isso resolver o acoplamento observado.
