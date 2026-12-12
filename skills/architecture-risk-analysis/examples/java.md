# Java scenario — order events after commit

Assess the next release cycle. Candidate risk ID: `missing-outbox`.

- J1 — The release requires an order event for every committed order. Operations has no replay tool or reconciliation source for missing events.
- J2 — A Java service commits the order transaction and then publishes from an in-process callback. The database transaction stores no durable publication intent. Publisher retries stop when the process exits.
- J3 — In the representative staging shutdown exercise, terminating the service after commit and before the callback completed left a committed order without an event. The release uses the same rolling restart procedure.

Produce a register entry, including evidence, current controls, mitigation, and a verification step.

## PT-BR — Eventos de pedidos após o commit

Avalie o próximo ciclo de release. ID do risco candidato: `missing-outbox`.

- J1 — A release exige um evento para cada pedido confirmado no banco. A operação não dispõe de ferramenta de reenvio nem de uma fonte para reconciliar eventos ausentes.
- J2 — Um serviço Java confirma a transação do pedido e então publica o evento por um callback no próprio processo. A transação não grava uma intenção durável de publicação. As novas tentativas terminam quando o processo encerra.
- J3 — Em um exercício representativo de encerramento em homologação, interromper o serviço após o commit e antes do fim do callback deixou um pedido confirmado sem evento. A release usa o mesmo procedimento de reinicialização gradual.

Preencha uma entrada no registro com evidências, controles atuais, mitigação e uma etapa de verificação.
