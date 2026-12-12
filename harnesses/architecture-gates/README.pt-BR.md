# Quality gates de arquitetura

Os exemplos utilizam o [mecanismo de políticas Go](../architecture-policy/README.pt-BR.md)
e a [referência ArchUnit para Java](../java-architecture/README.pt-BR.md).
O Foundation CI executa fixtures sintéticas do AEK; um resultado positivo mostra
que os exemplos funcionaram, não a conformidade de um projeto consumidor.
Cada equipe é responsável por suas regras, integração e isolamento. O AEK
complementa os controles de build, CI e segurança da plataforma hospedeira.

## Reprodução local

Na raiz do repositório, com Python 3, Java 17 e Maven:

```sh
python3 -m unittest discover -s harnesses/architecture-gates -p 'test_*.py'
mvn -B -ntp -f harnesses/java-architecture/pom.xml clean test
python3 harnesses/architecture-gates/verify_java_probe.py
```

O primeiro comando executa o analisador e a CLI de políticas Go nas fixtures
boas e ruins e verifica códigos de saída e evidências: aprovação, violação,
evidência incompleta, entrada inválida, escopo ausente e exceções válidas e
expiradas. A data fixa serve apenas à reprodução sintética. O segundo verifica
os testes Java conformes e os diagnósticos das violações e ciclos conhecidos.
O último executa uma falha ArchUnit intencional e só aprova quando o Maven
retorna código não zero com a regra e as classes esperadas. Falhas de
compilação, ferramenta ausente, tempo excedido ou outra falha bloqueiam.

O exemplo Java usa Maven e pode precisar de acesso inicial a repositórios de
artefatos aprovados para resolver dependências e plugins diretos fixados.
Consulte o README Java sobre dependências transitivas e limites do build. Os
exemplos não executam builds de aplicações consumidoras.

## Adoção

Defina e revise uma política própria com limites concretos de pacotes; a
política de exemplo representa a fixture sintética com violação. Gere o grafo
do snapshot aprovado e avalie-o. O exemplo POSIX abaixo é intencionalmente
bloqueado (o último comando retorna 1):

```sh
python3 plugins/dependency-analyzer/analyzer.py harnesses/go-architecture/fixtures/bad > graph.json
python3 harnesses/architecture-policy/engine.py \
  --graph graph.json --policy harnesses/architecture-policy/examples/go-policy.json \
  --date 2026-12-12
```

Para aplicação real, use entradas aprovadas do projeto e obtenha `--date` de um
**relógio UTC confiável do CI** a cada execução, por exemplo `date -u +%F`
em job controlado independentemente; o contribuidor não deve escolher a data.
Datas fixas são apenas para testes sintéticos. Gere a evidência e aplique a
política ao mesmo snapshot e escopo identificados, proteja sua proveniência e
guarde os relatórios quando apropriado. No pipeline confiável existente, execute
primeiro o analisador e interrompa em caso de falha; depois execute a CLI com
esse grafo, a política aprovada e a data confiável. Propague o código de saída
sem converter erros em sucesso e use o isolamento aprovado pela plataforma.
O código 0 indica aprovação (inclusive
com exceção exata válida), 1 indica violação sem supressão e 2 indica evidência
incompleta ou entrada inválida. Trate 1 e 2 como bloqueio. Exceções expiradas
não suprimem violações. Não use grafo antigo nem ignore erros para aprovar.

Para Java, integre testes ArchUnit revisados ao build existente e bloqueie
falhas de teste, compilação e ferramentas. Adapte a referência ao build do
projeto, inclusive Gradle quando apropriado. O exemplo usa Maven e não oferece
adaptador Java genérico para o mecanismo de políticas. Valide as classes
importadas e o escopo das regras para evitar aprovações vazias.

## Confiança e limitações

Proteja workflow de verificação, versões de ferramentas, políticas, aprovações
de exceções, relógio confiável e proveniência da evidência contra alterações
do contribuidor. Execute o gate confiável independentemente da configuração do
pull request. Configure e verifique status obrigatórios e proteção de branches
na plataforma hospedeira; este exemplo não estabelece nem comprova tais
configurações. Selecione o nome exato do status do job confiável na proteção da
branch ou ruleset, torne-o obrigatório, restrinja quem altera ou ignora a regra
e teste se uma falha bloqueia o merge. Use privilégios mínimos, acesso somente leitura, tempos limitados
e isolamento aprovado; não execute builds ou scripts não confiáveis com
credenciais privilegiadas. Evite `pull_request_target` para código não
confiável. As actions do AEK continuam fixadas por SHA completo e o checkout
não persiste credenciais.

O grafo Go é lexical, sem resolução pelo compilador: imports desconhecidos ou
potencialmente no escopo proibido e escopo ausente resultam em evidência
incompleta. Imports conhecidos fora do escopo continuam registrados. Valem as
limitações do analisador e de construções não suportadas. O gate Go não prova
comportamento em execução ou completude semântica. O sucesso das fixtures Java
tampouco comprova a arquitetura do projeto. Consulte a documentação dos
harnesses e do analisador. Para comparar baselines, veja o
[fitness harness](../architecture-fitness/README.pt-BR.md). Não há avaliação
genérica de políticas Java.
