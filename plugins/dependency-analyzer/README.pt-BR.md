# Analisador de dependências

[English](README.md)

Modos: Assess. Ferramenta Python 3 com biblioteca padrão que lê um snapshot local e emite um grafo JSON determinístico. Não executa comandos, hooks ou ferramentas de build do projeto alvo e não abre conexões de rede.

```sh
python3 plugins/dependency-analyzer/analyzer.py /caminho/do/snapshot
python3 -m unittest discover -s plugins/dependency-analyzer -p 'test_*.py'
```

## Escopo e saída

O diretório selecionado define o escopo. A recursão exclui `.git`, `vendor`, `node_modules`, arquivos e diretórios com links simbólicos e junções de diretórios do Windows quando suportadas pelo Python. Em Go, a identidade do pacote usa o módulo `go.mod` mais próximo e o diretório do arquivo. Em Java, usa a declaração do pacote. Os nós são pacotes, inclusive isolados. Cada aresta direcionada representa um par distinto de pacotes, independentemente do número de arquivos ou imports. A evidência lista caminhos relativos distintos. Ciclos são componentes fortemente conexos com dois ou mais pacotes. Imports do próprio pacote são excluídos. A ordem é estável e os caminhos usam barras normais.

A saída contém `schema_version`, `nodes`, `edges`, `cycles`, `unresolved_imports` e `limitations`. Imports externos e não suportados permanecem sem resolução. A ausência de uma aresta não comprova a ausência de dependência. Uma aresta indica referência léxica de import, sem comprovar resolução pelo compilador ou dependência em execução. Imports Java são interpretados como pacote mais nome final de classe apenas quando o pacote está no escopo. Imports estáticos e com curinga ficam sem resolução. Tipos internos, referências implícitas no mesmo pacote, tipos totalmente qualificados, reflexão, código gerado e metadados de módulos e builds estão fora da cobertura.

Imports Go são associados a diretórios dos módulos analisados. Build tags, plataformas, arquivos gerados, cgo, separação de pacotes de teste e semântica de workspace ou replace não são avaliados. Um import pode aparecer mesmo quando excluído de um build específico. Os analisadores Java e Go reconhecem sintaxe limitada e não são compiladores. Comentários, strings e literais de caracteres, blocos de texto Java e strings brutas Go são mascarados antes de localizar declarações. Formas léxicas não suportadas e fontes malformadas ainda podem causar referências ausentes ou extras. Confira os achados no código e na configuração de build. Declarações de import não suportadas e ausência de pacote ou módulo Go interrompem a análise. Pacote Java padrão não é suportado. Erros de leitura, UTF-8 inválido, caminhos de módulos Go duplicados, arquivos maiores que 2 MiB, mais de 20.000 arquivos elegíveis, mais de 64 MiB no total, mais de 100.000 entradas encontradas ou mais de 10.000 diretórios encontrados (incluindo a raiz) encerram com código 2 sem emitir JSON. Os limites de entradas e diretórios incluem arquivos de outros tipos e os próprios diretórios excluídos. O conteúdo dos diretórios excluídos não é percorrido.

## Segurança e limites

A análise é somente leitura e nunca executa código do repositório. Links simbólicos são ignorados e os arquivos são verificados antes e depois da abertura quando possível. As verificações de arquivo não substituem isolamento nem impedem todas as corridas de substituição de caminhos. Analise um snapshot imutável em ambiente com isolamento de arquivos e rede aprovado pela organização, sem credenciais herdadas, conforme o [critério de segurança corporativa](../../docs/pt-BR/enterprise-adoption-security.md). Bloqueie o uso se faltar isolamento exigido. A saída pode expor caminhos e nomes de imports.

O grafo e suas evidências permanecem em memória. O custo cresce com tamanho, arquivos, imports e arestas, além da ordenação. O teste sintético de 1.000 arquivos exercita a leitura e o teste de 3.000 nós verifica ciclos. Eles não garantem desempenho em produção. Escopo e contagens refletem os arquivos encontrados, sem cobrir toda a semântica das linguagens. A abordagem pode apoiar métricas futuras, sem calculá-las. Conceitos relacionados estão em Richards e Ford, *Fundamentals of Software Architecture*, segunda edição, capítulos 3 e 8.
