# Política das fixtures sintéticas

[English](README.md)

Os trechos mostram pontos de chamada do domínio de Pedidos. Faturamento e Estoque são os responsáveis declarados nas fixtures. Os contextos podem compartilhar processo e servidor de banco de dados. Revise um trecho por vez conforme estas regras.

- **DBR-1 — Propriedade de Faturamento.** Somente Faturamento grava em `billing.invoices`. Pedidos deve solicitar a liquidação por meio do contrato público `settleInvoice`. Faturamento valida os invariantes e responde com sucesso ou erro. A implementação de Faturamento está fora do escopo.
- **DBR-2 — Propriedade de Estoque.** Pedidos pode consultar a quantidade disponível pelo contrato público `AvailableToPromise`. Consultas diretas de Pedidos a `inventory.stock` são proibidas, inclusive leituras. Estoque calcula a quantidade disponível e pode retornar um erro. A implementação de Estoque está fora do escopo.

Cada par de trechos mantém a mesma responsabilidade do consumidor. Os trechos compilam de forma independente sem dependências de aplicação. Eles oferecem evidências para revisão de código e não se conectam a um banco.
