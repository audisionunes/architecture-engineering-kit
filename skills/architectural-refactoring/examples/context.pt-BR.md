# Cenários sintéticos

Todos os sistemas e registros são sintéticos. Não execute nem altere as fixtures.

- **java-cycle:** `examples/java/src/a/A.java` e `examples/java/src/b/B.java` formam um ciclo. J1 registra o cálculo público de total; J2 exige preservar total e API; J3 informa que não há teste de caracterização. Considere fronteira local somente após o teste existir.
- **go-concentration:** `examples/go/order/order.go` coordena faturamento e marketing. G1 descreve donos de negócio independentes, G2 exige preservar persistência e campanha, e G3 identifica teste de regressão ausente. Considere separação local após os testes.
- **keep:** K1 registra contrato de validação Go estável com vários consumidores, K2 registra um dono e K3 confirma testes de compatibilidade. Não divida apenas para reduzir fan-in.
- **incompatible:** M1 registra snapshot anterior de um pacote na revisão A e M2 registra snapshot posterior com outro escopo e versão do analisador. Os resultados não são comparáveis. Nenhuma melhoria foi medida.
- **greenfield:** P1 é um diagrama Java proposto sem código ou métricas. P2 define comportamento esperado e P3 exige revisão do design. Não apresente valores previstos como medidos.
