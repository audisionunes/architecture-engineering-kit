# Harness de arquitetura Go

[English](README.md)

Modos: Govern, Assess. Esta verificação consome a saída de produção do schema 2 do [Analisador de Dependências](../../plugins/dependency-analyzer/README.pt-BR.md) para aplicar uma direção de import Go explicitamente proibida. O schema 1 é rejeitado porque a contagem incluía testes. Usa a biblioteca padrão do Python 3, executa localmente e offline e não executa código, builds ou hooks do alvo. Complementa o CI ou harness de agentes; a plataforma hospedeira mantém orquestração, especificações, permissões e isolamento. Não há certificação de plataforma específica.

## Execute o exemplo sintético

Na raiz do repositório, em ambiente isolado aprovado:

```sh
python3 plugins/dependency-analyzer/analyzer.py harnesses/go-architecture/fixtures/good > graph.json
python3 harnesses/go-architecture/check.py graph.json --rule-id DOMAIN-001 --source example.org/good/domain --forbidden example.org/good/infrastructure
python3 -m unittest discover -s harnesses/go-architecture -p 'test_*.py'
```

O redirecionamento grava `graph.json` no caminho escolhido, fora do snapshot analisado. A fixture válida deve produzir `pass`. A suíte também gera o grafo inválido e espera que `DOMAIN-001` identifique `domain/order.go`. Ela verifica uma armadilha de import em string, escopos ausentes, entradas malformadas, imports não resolvidos, códigos de saída e repetibilidade.

## Regra, saída e limites

O comando verifica **uma regra do projeto** por execução. Os prefixos são caminhos de import Go sem `go:`; correspondem ao pacote exato ou descendentes separados por `/`. Ambos os escopos devem conter ao menos um pacote observado. O exemplo proíbe imports de domínio para infraestrutura. Essa é uma política da fixture e não um estilo obrigatório.

A saída é JSON determinístico com `schema_version`, `status`, ID e prefixos da regra, SHA-256 do grafo canônico, violações com origem, destino e caminhos relativos, imports não resolvidos no escopo de origem e limitações da entrada. Saída **0** indica ausência de violação no grafo observado, **1** indica violação sem imports não resolvidos que bloqueiem a regra e **2** indica evidência incompleta, entrada inválida ou falha da ferramenta. Resultados incompletos ainda mostram violações observadas. Entrada inválida produz diagnóstico em stderr sem JSON parcial. Arquivos acima de 64 MiB, links simbólicos como grafo, esquemas não suportados, entradas malformadas, arestas duplicadas e escopos ausentes falham.

Imports desconhecidos ou internos ausentes no escopo de origem produzem estado incompleto. Imports da biblioteca padrão comprovados pelo inventário e externos declarados no go.mod ficam registrados em `out_of_scope_imports`, sem bloquear apenas quando o caminho exato está fora do prefixo proibido. Um import conhecido dentro do escopo proibido permanece incompleto. Declarações e inventário não comprovam existência ou resolução pelo compilador. Os limites entre segmentos são respeitados. Aprovação refere-se somente à direção léxica observada, não ao build completo ou execução.

## Escopo e adoção

Os módulos das fixtures declaram Go 1.22. O analisador não verifica versões da linguagem nem chama o compilador Go. Aplicam-se seus limites documentados de sintaxe e descoberta de módulos. Arquivos Go de teste são excluídos; build tags, sistema ou arquitetura, código gerado, cgo, `go.work`, substituições locais e resolução externa não são modelados. Arquivos de plataformas inativas podem ser incluídos. Imports são observações léxicas e o JSON não é autenticado nem comprova sua origem. Confirme proveniência, metadados de módulos e escopo independentemente. Ciclos do analisador estão fora desta regra; o compilador Go rejeita ciclos reais.

Para um projeto autorizado, escolha prefixos e ID estável apropriados, obtenha o grafo de snapshot imutável e integre o comando e seu código de saída ao CI existente. Preserve as restrições sobre evidências incompletas. A organização deve fornecer isolamento aprovado de arquivos e rede, sem credenciais herdadas, conforme o [critério de segurança corporativa](../../docs/pt-BR/enterprise-adoption-security.md). Verificações de arquivos não impedem todas as corridas de substituição de caminhos. Não execute builds arbitrários do alvo automaticamente.

O [harness Java com ArchUnit](../java-architecture/README.pt-BR.md) analisa classes Java compiladas. Este exemplo Go usa evidências léxicas de código-fonte. O capítulo 6, “Governance and Fitness Functions”, de Richards e Ford, *Fundamentals of Software Architecture*, segunda edição, fundamenta a verificação automatizada. Esta regra e o contrato JSON são escolhas do AEK. O mecanismo de políticas #15, os controles de CI #16 e a composição de fitness #39 continuam como capacidades planejadas separadas.
