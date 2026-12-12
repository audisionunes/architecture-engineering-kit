# Contexto das fixtures

Revise cada escopo independentemente. Os caminhos são relativos ao diretório da skill.

- J1 — `examples/java-good/src/checkout/Checkout.java` realiza um cálculo de total com propósito coeso.
- J2 — `examples/java-bad/src/checkout/Checkout.java` invoca persistência de faturamento e agendamento de marketing.
- J3 — Neste caso sintético, registros de negócio atribuem atividades a equipes e motivos de mudança distintos.
- G1 — `examples/go-good/validate/validate.go` expressa um invariante. Uma pequena função Go não comprova abstração inadequada.
- G2 — `examples/go-bad/checkout/checkout.go` invoca persistência de faturamento e agendamento de marketing.
- G3 — Neste caso sintético, registros atribuem atividades a equipes e motivos de mudança distintos.
- H1 — O candidato Java tem vários colaboradores. Sem histórico de mudanças, a propagação repetida é desconhecida.
- P1 — O exemplo Go é somente um design proposto. Não há histórico de implementação ou comportamento em execução.

Todos os registros são sintéticos. Uma chamada não comprova impacto em execução. Preserve o comportamento e busque contraevidências antes de propor mudanças.
