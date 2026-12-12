# Métricas de arquitetura

[English](README.md)

Modos: Assess, Govern. Esta ferramenta Python 3 offline lê um grafo JSON produzido pelo [Analisador de Dependências](../dependency-analyzer/README.pt-BR.md). Ela não examina nem executa o repositório alvo. Trate o grafo e a saída como dados potencialmente sensíveis. Siga o [critério de segurança corporativa](../../docs/pt-BR/enterprise-adoption-security.md) e use um snapshot imutável em ambiente isolado aprovado.

```sh
python3 plugins/dependency-analyzer/analyzer.py /caminho/do/snapshot > graph.json
python3 plugins/architecture-metrics/metrics.py graph.json --snapshot revisao-exemplo
python3 -m unittest discover -s plugins/architecture-metrics -p 'test_*.py'
```

O redirecionamento grava o grafo no caminho escolhido. Use um caminho fora do snapshot alvo. A ferramenta de métricas lê graph.json e escreve JSON na saída padrão.

## Definições e evidências

Um pacote é um nó Java ou Go do esquema 1. Cada par de pacotes internos com dependência direcionada é contado uma vez, independentemente do número de imports ou arquivos. Arestas para o próprio pacote são excluídas pelo contrato do grafo. São imports estáticos observados, sujeitos às limitações léxicas e de configuração de build do analisador. Imports não resolvidos, dependências externas e relações implícitas ou de execução estão ausentes. Os resultados são observações parciais mesmo com lista de imports não resolvidos vazia. Eles não comprovam um grafo completo de compilação ou execução.

| Métrica | Fórmula e interpretação | Evidências e limitações |
| --- | --- | --- |
| Ca | Quantidade de pacotes no escopo que importam este pacote. | Arestas de entrada. Consumidores externos ou não resolvidos estão ausentes, então zero significa nenhum observado. |
| Ce | Quantidade de pacotes no escopo importados por este pacote. | Arestas de saída. Imports externos e não resolvidos são excluídos. |
| I | Ce / (Ca + Ce). | Usa Ca e Ce observados. Denominador zero produz `null` com motivo `zero_coupling`. |
| A | Tipos abstratos / total de tipos em componente ou pacote. | `null` com motivo `type_evidence_not_available`. O esquema 1 não fornece classificação confiável de tipos Java nem equivalente Go. Interfaces Go e implementações implícitas não definem uma população de tipos diretamente comparável. |
| D | Valor absoluto de A + I − 1. | `null` porque A está indisponível. |

O livro aborda modularidade, acoplamento, abstração, instabilidade e distância no capítulo 3, “Measuring Modularity” e “Distance from the Main Sequence”. Contagem por pacote, exclusão de arestas externas, tratamento de tipos ausentes e campos JSON são decisões do AEK. Não há limites universais nem veredictos de qualidade. Relações de dependência não são necessariamente fronteiras de componentes. Métricas de componentes e sistema estão indisponíveis porque não há modelo ou escopo de componentes fornecido.

## Comparação e reprodução

Informe um identificador estável do snapshot, como o SHA de um commit revisado. A ferramenta o registra sem verificar o repositório. O resultado inclui a versão do esquema, SHA-256 do JSON canônico de entrada, quantidade de imports não resolvidos e limitações do analisador. Compare resultados somente após conferir versão do analisador, esquema, premissas de linguagem e build, escopo de pacotes e definições. É esperado que o hash do grafo mude quando a entrada mudar. Dependências ausentes ou mudanças de cobertura podem invalidar comparações. A ferramenta não obtém nem verifica revisões.

Esquema inválido, nós ou arestas duplicados, dados malformados e entradas acima de 64 MiB encerram com código 2 e sem JSON parcial. O grafo e o resultado são mantidos em memória. A execução confirma a aritmética sobre o grafo fornecido, sem validar sua completude ou comprovar isolamento do agente.
