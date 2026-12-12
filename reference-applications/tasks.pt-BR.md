# Tarefas sintéticas de manutenção

São entradas para avaliações futuras, não alterações concluídas nem resultados
de modelos. Use a mesma revisão inicial, testes e texto em comparações
equivalentes. Forneça aos agentes apenas os arquivos pertinentes e a tarefa.

## Java: preservar cotações ao permitir outro formato de recibo

A equipe de produto quer adicionar outro formato de recibo futuramente sem
alterar o cálculo de preços. Faça uma mudança limitada que permita essa
extensão e preserve o comportamento público atual.

Aceitação: os testes existentes de cotação e armazenamento passam; preços
válidos e inválidos listados mantêm os resultados; o texto atual do recibo
continua idêntico; a evidência arquitetural mostra a remoção da dependência
documentada do domínio para infraestrutura. Informe as verificações executadas.
O `ArchitectureEvidenceTest` do baseline espera intencionalmente a violação
antiga; substitua essa expectativa por uma restrição aprovada na mudança e
verifique sua execução contra as classes da aplicação.

## Go: preservar cotações ao permitir outro formato de recibo

A equipe de produto quer adicionar outro formato de recibo futuramente sem
alterar o cálculo de preços. Faça uma mudança limitada que permita essa
extensão e preserve o comportamento público atual.

Aceitação: `go test ./...` passa offline; preços válidos e inválidos listados
mantêm os resultados; cotações salvas e ausentes comportam-se como antes; o
texto atual do recibo continua idêntico; a regra de fronteira do projeto deixa
de apontar a dependência do domínio para auditoria. Informe as verificações
executadas e mantenha falhas por evidência incompleta.

## Ambas: adicionar consulta de existência

Permita consultar se um ID de cotação está presente. Um ID salvo deve estar
presente, um ID desconhecido não; substituir uma cotação salva deve preservar
o comportamento de consulta. Adicione testes funcionais e mantenha os
existentes passando. Não presuma que um estilo arquitetural específico seja
obrigatório.
