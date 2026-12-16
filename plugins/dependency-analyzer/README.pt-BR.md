# Analisador de dependências

[English](README.md)

Modos: Assess. Ferramenta Python 3 com biblioteca padrão que lê um snapshot local e emite um grafo JSON determinístico. Não executa comandos, hooks ou ferramentas de build do projeto alvo e não abre conexões de rede.

```sh
python3 plugins/dependency-analyzer/analyzer.py /caminho/do/snapshot
python3 -m unittest discover -s plugins/dependency-analyzer -p 'test_*.py'
```

## Escopo e saída

O diretório selecionado define o escopo. A recursão exclui `.git`, `vendor`, `node_modules`, arquivos e diretórios com links simbólicos e junções de diretórios do Windows quando suportadas pelo Python. Em Go, a identidade do pacote usa o módulo `go.mod` mais próximo e o diretório do arquivo. Em Java, usa a declaração do pacote. Os nós são pacotes, inclusive isolados. Cada aresta direcionada representa um par distinto de pacotes, independentemente do número de arquivos ou imports. A evidência lista caminhos relativos distintos. Ciclos são componentes fortemente conexos com dois ou mais pacotes. Imports do próprio pacote são excluídos. A ordem é estável e os caminhos usam barras normais.

O schema 2 declara escopo `go-production-java-all-lexical-v1`: arquivos Go `_test.go` são excluídos antes da leitura, inclusive pacotes externos e exclusivamente de teste. A saída registra sua quantidade, metadados de módulos e require, versão do inventário, nós, arestas, ciclos, imports não resolvidos classificados e limitações. Imports internos resolvidos aparecem em arestas; imports Go não resolvidos recebem `internal-unresolved`, `stdlib`, `declared-external` ou `unknown`, com arquivos e evidência de classificação quando aplicável. Imports Java não resolvidos são identificados separadamente. O schema 1 é incompatível e deve ser regenerado; não compare as contagens antigas e novas como equivalentes.

A biblioteca padrão usa inventário offline de diretórios do código-fonte Go 1.23.12 no [commit dd8b7ad9268c2fbde675132a41b4e4da02eef94d](https://github.com/golang/go/tree/dd8b7ad9268c2fbde675132a41b4e4da02eef94d/src), projeto Go sob licença BSD-3-Clause. A lista deriva dos diretórios sob `src` com arquivos `.go` que não sejam testes, excluindo `cmd`, `internal`, `vendor`, `testdata`, diretórios iniciados por sublinhado e `builtin`. Estar no inventário indica pacote no código-fonte, não disponibilidade no toolchain ou plataforma alvo. Pacotes mais novos, internos ou omitidos permanecem desconhecidos. Caminhos sem ponto não provam que sejam da biblioteca padrão.

Para classificação externa, o `require` suportado do módulo mais próximo fornece prefixo e evidência do `go.mod`; prefixos respeitam segmentos separados por barra. Isso não comprova existência, instalação ou resolução do pacote. Sintaxe de require não suportada falha de forma fechada. Workspaces, replaces, build tags e plataformas não são resolvidos. Ausência de aresta não comprova ausência de dependência. A aresta é import léxico, sem comprovar resolução ou execução. Imports Java estáticos e com curinga permanecem não resolvidos; tipos internos e referências implícitas não são resolvidos por tipo.

Imports Go são associados a diretórios dos módulos analisados. Build tags, plataformas, arquivos gerados, cgo e semântica de workspace ou replace não são avaliados. Um import pode aparecer mesmo quando excluído de um build específico. Os analisadores Java e Go reconhecem sintaxe limitada e não são compiladores. Comentários e literais são mascarados antes de localizar declarações. Formas não suportadas e fontes malformadas ainda podem causar referências ausentes ou extras. Confira os achados no código e na configuração de build. Imports ou require não suportados, ausência de pacote ou módulo e pacote Java padrão interrompem a análise. Erros de leitura, UTF-8 inválido, caminhos de módulos Go duplicados, arquivos analisados maiores que 2 MiB, mais de 20.000 arquivos elegíveis, mais de 64 MiB no total, mais de 100.000 entradas encontradas ou mais de 10.000 diretórios encontrados (incluindo a raiz) encerram com código 2 sem emitir JSON. Arquivos de teste excluídos ainda contam nos limites de descoberta e bytes totais. Os limites incluem entradas de outros tipos e os próprios diretórios excluídos; seu conteúdo não é percorrido.

Os testes sintéticos de linguagem Java 17/21/25 estão na [matriz de compatibilidade](../../harnesses/java-architecture/COMPATIBILITY.pt-BR.md). Imports de módulo e arquivos compactos Java 25 não são suportados e terminam com código 2 sem grafo parcial. Imports explícitos nos records, tipos sealed e padrões testados são apenas observações léxicas; dependências implícitas permanecem indisponíveis.

## Segurança e limites

A análise é somente leitura e nunca executa código do repositório. Links simbólicos são ignorados e os arquivos são verificados antes e depois da abertura quando possível. As verificações de arquivo não substituem isolamento nem impedem todas as corridas de substituição de caminhos. Analise um snapshot imutável em ambiente com isolamento de arquivos e rede aprovado pela organização, sem credenciais herdadas, conforme o [critério de segurança corporativa](../../docs/pt-BR/enterprise-adoption-security.md). Bloqueie o uso se faltar isolamento exigido. A saída pode expor caminhos e nomes de imports.

O grafo e suas evidências permanecem em memória. O custo cresce com tamanho, arquivos, imports e arestas, além da ordenação. O teste sintético de 1.000 arquivos exercita a leitura e o teste de 3.000 nós verifica ciclos. Eles não garantem desempenho em produção. Escopo e contagens refletem os arquivos encontrados, sem cobrir toda a semântica das linguagens. A abordagem pode apoiar métricas futuras, sem calculá-las. Conceitos relacionados estão em Richards e Ford, *Fundamentals of Software Architecture*, segunda edição, capítulos 3 e 8.
