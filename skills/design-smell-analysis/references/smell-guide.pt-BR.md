# Guia de evidências para problemas de design

[English](smell-guide.md)

O capítulo 3 de Richards e Ford, *Fundamentals of Software Architecture*, segunda edição, aborda modularidade, coesão e acoplamento. As categorias, perguntas sobre SOLID e critérios abaixo são heurísticas do AEK e não atribuem esse catálogo ao livro. Use Architecture Review e Modularity Analysis para seus procedimentos de evidência e proveniência.

| Candidato | Evidência e aplicabilidade | Contraevidência e limites |
| --- | --- | --- |
| God Class ou concentração de responsabilidades | Rastreie decisões, responsáveis e motivos de mudança distintos na mesma classe, pacote ou grupo de funções. Aplica-se a Java e Go. | Tamanho isolado é insuficiente. Algoritmos coesos, despachantes de protocolo e código gerado podem ser justificados. |
| Feature Envy | Uma rotina coordena repetidamente dados e comportamento de outro módulo sem responsabilidade própria clara. Examine chamadas e propriedade. | Orquestração pública, adaptadores e modelos de leitura podem ser adequados. Contagem de acessos não comprova o problema. |
| Shotgun Surgery | Alterações de um requisito afetam repetidamente vários módulos. Examine histórico real e causalidade. | Um commit ou contagem de imports não comprova repetição. Registre suspeita como hipótese. |
| Long Method | Decisões ou etapas distintas são difíceis de verificar separadamente e testes mostram atrito. Examine fluxo e propósito. | Algoritmo coeso, código gerado ou protocolo sequencial pode ser mais claro intacto. Não use limite fixo de linhas. |
| Abstração inadequada | Indireção oculta responsabilidade, adiciona variação sem uso ou coordenação sem necessidade concreta. Examine consumidores e alternativas. | Uma interface pequena no consumidor Go ou adaptador Java pode expressar um contrato real. |
| Preocupação relacionada a SOLID | Relacione responsabilidade, substituição ou dependência a um requisito e fluxo reais. | SOLID depende do contexto. Não exija herança ou interfaces em Go nem infira violação pelo nome. |

Separe observações estáticas de comportamento em execução. Um teste demonstra apenas as condições exercitadas. Um validador compartilhado com muitos consumidores pode ser intencional. Preserve designs úteis quando faltarem evidências.
