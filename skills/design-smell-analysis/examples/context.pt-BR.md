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

- E1 — `examples/java-envy-positive/Fixture.java`. O cálculo usa repetidamente detalhes privados de pedido e as regras pertencem ao pedido.
- E2 — `examples/java-envy-negative/Fixture.java`. O cálculo chama uma operação pública de pedido, cuja responsabilidade permanece no pedido.
- S1 — `examples/go-shotgun-positive/fixture.go`. Três alterações sintéticas independentes da política exigiram modificar quatro módulos; os registros estão na fixture.
- S2 — `examples/go-shotgun-negative/fixture.go`. Um único ajuste tocou quatro módulos e não há histórico adicional; repetição permanece desconhecida.
- L1 — `examples/java-long-positive/Fixture.java`. O método combina validação, imposto, persistência e notificação. Registros sintéticos atribuem esses temas a equipes diferentes e revisores relatam dificuldade em testá-los isoladamente.
- L2 — `examples/java-long-negative/Fixture.java`. O laço implementa um único cálculo coeso; a extensão por si só não evidencia problema.
- A1 — `examples/go-abstraction-positive/fixture.go`. Wrapper apenas repassa a chamada e não há outro comportamento ou implementação planejada na fixture.
- A2 — `examples/go-abstraction-negative/fixture.go`. A interface no consumidor representa um contrato necessário para provedores independentes documentados.
- O1 — `examples/java-solid-positive/Fixture.java`. O requisito exige alternar provedores em testes e produção, mas o serviço instancia diretamente um único fornecedor.
- O2 — `examples/java-solid-negative/Fixture.java`. A interface atende ao requisito explícito de selecionar provedores; ausência de camadas extras é aceitável.

Todos os registros são sintéticos. Uma chamada não comprova impacto em execução. Preserve o comportamento e busque contraevidências antes de propor mudanças.
