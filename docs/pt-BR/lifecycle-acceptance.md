# Cenários futuros de aceitação do produto

Estes cenários definem a aceitação esperada de ponta a ponta. Ainda não foram implementados nem avaliados.

## Projeto novo

Dados requisitos e restrições de negócio, o fluxo propõe e justifica uma arquitetura, gera uma estrutura funcional Java ou Go após aprovação explícita, valida restrições arquiteturais e documenta decisões e contrapartidas. Casos sintéticos devem demonstrar que o projeto compila, suas verificações passam e uma violação intencional falha.

## Sistema existente

Dada uma aplicação existente, o fluxo avalia acoplamento, coesão e problemas de design, estabelece métricas determinísticas de referência e propõe uma arquitetura alvo. Após aprovação explícita, executa refatorações incrementais preservando comportamento, contratos e integridade dos dados. Compara métricas antes e depois no mesmo escopo e com as mesmas versões das ferramentas e verifica regressões. Testes de caracterização, contratos, verificações de dados e uma violação arquitetural intencional fornecem evidências. Métricas indisponíveis são registradas como tal.
