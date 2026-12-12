# Mecanismo de políticas arquiteturais

[English](README.md)

Modos: Govern, Assess. Esta ferramenta Python 3 offline e somente leitura avalia uma política JSON sobre o grafo de produção schema 2 do Analisador de Dependências, chamando a [verificação Go existente](../go-architecture/README.pt-BR.md). Grafos schema 1 são incompatíveis e produzem resultado incompleto; os schemas da política e do relatório continuam na versão 1. Não executa projetos alvo, comandos ou expressões de políticas, não acessa a rede, não substitui CI ou ambiente de agentes e não implementa baselines ou ratchets.

## Exemplo

Na raiz do repositório, em ambiente isolado aprovado:

```sh
python3 plugins/dependency-analyzer/analyzer.py harnesses/go-architecture/fixtures/bad > graph.json
python3 harnesses/architecture-policy/engine.py --policy harnesses/architecture-policy/examples/go-policy.json --graph graph.json --date 2026-12-12
python3 -m unittest discover -s harnesses/architecture-policy -p 'test_*.py'
```

Grave `graph.json` fora do snapshot alvo. O exemplo relata a violação observada de domínio para infraestrutura e retorna 1. Entrada e saída podem conter caminhos sensíveis e devem permanecer em armazenamento aprovado. O [critério de segurança corporativa](../../docs/pt-BR/enterprise-adoption-security.md) exige que a organização forneça e verifique isolamento, saída de rede e credenciais.

## Esquema de política 1

O objeto raiz contém exatamente `schema_version` (inteiro 1), `rules` (lista não vazia, até 100) e `exceptions` (lista de até 10.000). Campos ou versões desconhecidos falham. IDs das regras são únicos e seguem a convenção da verificação Go. Cada regra contém exatamente:

```json
{"id":"DOMAIN-001","kind":"go-import-boundary","language":"go",
 "source":"example.org/bad/domain","forbidden":"example.org/bad/infrastructure"}
```

Os valores são prefixos Go sem `go:`, correspondendo ao pacote exato e descendentes separados por `/`. Pares de escopo duplicados e origem/destino iguais são rejeitados. Ambos os escopos precisam conter pacotes observados no grafo. Tipos e linguagens não suportados, inclusive regras Java, são rejeitados. A política não pode conter comandos ou código executável.

Uma exceção opcional identifica um achado exato, sem padrão:

```json
{"id":"EX-1","rule_id":"DOMAIN-001","source":"go:example.org/bad/domain",
 "target":"go:example.org/bad/infrastructure","rationale":"migration",
 "owner":"team","approval":"review-123","expires":"2026-12-31"}
```

Todos os campos são obrigatórios. IDs e identidades são únicos, a regra deve existir e os pacotes exatos devem pertencer ao escopo. Curingas, exceções amplas e duplicadas são rejeitados. Justificativa, responsável e aprovação são referências fornecidas pelo usuário, sem comprovar autorização. A data obrigatória `--date YYYY-MM-DD` torna a expiração reproduzível. Para aplicação obrigatória, obtenha a data de um relógio confiável do CI em workflow protegido, usando um fuso acordado como UTC; não aceite data controlada por contribuidor. A exceção vale até a data de expiração inclusive. A saída informa `applied`, `expired` ou `unmatched`. Exceções expiradas não suprimem achados. A organização deve verificar as aprovações separadamente.

## Resultados e precedência

A saída de esquema 1 inclui data explícita, hashes SHA-256 canônicos do grafo e da política, resultados por regra, identidades e arquivos de todos os achados, supressões, IDs e registros de exceção, estado da ferramenta anterior e limitações. Achados originais permanecem visíveis quando dispensados.

- Saída **0** indica `pass`: nenhuma violação não dispensada e nenhuma regra incompleta. A auditoria pode conter achados com exceção.
- Saída **1** indica `violation`: pelo menos uma violação sem exceção e nenhuma regra incompleta.
- Saída **2** indica `incomplete` quando qualquer regra obrigatória carece de evidências, inclusive junto a violações ou após dispensá-las. Política ou JSON inválido, entrada inacessível e falha da ferramenta também retornam 2 com diagnóstico e sem JSON parcial.

Imports desconhecidos ou internos ausentes no escopo de origem tornam o resultado incompleto. Caminhos da biblioteca padrão comprovados pelo inventário e externos declarados fora da direção proibida aparecem em `out_of_scope_imports`, sem comprovar existência do pacote. Imports potencialmente no escopo proibido, escopos ausentes ou grafo malformado produzem regra incompleta. Uma exceção nunca altera esse estado. Regras e achados são ordenados deterministicamente. Permanecem limitações de build tags, workspace e resolução externa. Um hash identifica a entrada, sem comprovar autenticidade do snapshot, autorização ou completude. Verifique a proveniência independentemente.

## Contrato para adaptador Java

O projeto ArchUnit da [#12](../java-architecture/README.pt-BR.md) é uma suíte de referência e não um executor genérico de políticas. Regras Java e relatórios externos não são suportados. Um adaptador futuro deve declarar versão de esquema e ID da regra, retornar `pass`, `violation` ou `incomplete`, incluir evidência exata e identidade estável, registrar ferramenta, versão, snapshot e escopo, distinguir execução ausente ou falha de violação e preservar limitações. Ele não deve executar builds sem aprovação. Este contrato de integração é proposto, sem adaptador implementado.

As entradas são limitadas a 64 MiB cada pelo leitor reutilizado; o custo também cresce com regras e arestas. Não substitua arquivos simultaneamente durante a leitura; o isolamento do sistema operacional é a fronteira de segurança. O capítulo 6, “Governance and Fitness Functions”, de Richards e Ford, *Fundamentals of Software Architecture*, segunda edição, fundamenta verificações automáticas. Este esquema, mecanismo de exceções e precedência são escolhas do AEK.
