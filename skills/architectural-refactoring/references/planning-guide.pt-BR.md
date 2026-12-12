# Guia de planejamento

[English](planning-guide.md)

Richards e Ford, *Fundamentals of Software Architecture*, segunda edição, capítulos 3 e 8, abordam modularidade e componentes. O capítulo 6 trata de funções de adequação e o 21 de decisões. O fluxo de aprovação, os campos do plano e o ROI direcional são escolhas de engenharia do AEK.

Comece com uma referência rastreável do estado atual e um alvo proposto. Compare manter o desenho, uma alteração local e uma alternativa maior em relação ao resultado de negócio. Escopo e reversibilidade importam junto com impacto e esforço. Uma mudança local pode ser preferível mesmo quando altera mais linhas.

Uma referência confiável registra ferramenta e versão, revisão e escopo, contratos, testes e medições ausentes. Uma comparação antes/depois exige mesmo escopo, versões e critérios de contagem. Caso contrário, informe que a comparação está indisponível. A direção prevista é hipótese até ser medida.

Para cada etapa, identifique pré-requisitos de caracterização, invariantes de comportamento, contratos, dados e implantação, comandos ou verificações planejadas, critérios de aprovação e rollback. Uma verificação proposta não é um teste executado. Exija autorização humana para cada alteração e aprovação separada para mudanças semânticas, de esquema, API ou fronteira de implantação. Pare em falha ou impossibilidade de verificar um controle obrigatório. Use testes existentes. O harness de adequação #39 está planejado e ainda não é uma dependência implementada.
