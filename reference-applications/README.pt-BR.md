# Aplicações de referência

[English](README.md)

Modos: Assess, Transform e Govern. Estes exemplos independentes em Java 17 e
Go representam o mesmo serviço legado de cotações. Usam dados sintéticos, sem
serviços externos ou dependências pagas obrigatórias. São separados das
fixtures unitárias menores porque combinam comportamento de negócio, testes
funcionais e evidências arquiteturais para futuras avaliações de manutenção.
Não implementam fluxos de modernização nem medem eficácia de modelos. Fornecem
entradas compartilhadas para readiness (#44), ROI (#45), fluxos de design e
modernização (#40/#41), avaliações (#26) e benchmarks (#46); nenhuma dessas
capacidades é implementada aqui.

## Negócio e fronteiras declaradas

Uma cotação aceita de 1 a 1.000.000 de centavos, inclusive. Clientes
recorrentes recebem desconto igual a `price / 10`, arredondado para baixo em
centavos, quando o preço é pelo menos 10.000 centavos. Os demais pagam o preço
original. O recibo é `Total: N cents`. O armazenamento em memória salva e
recupera cotações por ID; IDs desconhecidos estão ausentes. Os testes
funcionais cobrem limites, arredondamento, entrada inválida, recibo e guarda.

A restrição deste projeto sintético determina que o cálculo da cotação não
dependa da infraestrutura de formatação do recibo. A regra Go
[`QUOTE-BOUNDARY`](go/policy.json) considera `domain -> audit` uma
violação; `storage -> domain` é permitido. O teste Java ArchUnit proíbe a
direção análoga `domain -> infrastructure`. Também há um ciclo observado
entre domínio e infraestrutura em Java. São violações das restrições explícitas
destas fixtures, não regras universais de arquitetura. Se outra divisão de
módulos melhoraria a manutenção é uma hipótese dependente do contexto.

O teste externo Go `domain_test` importa storage, que importa domain. Testes
são excluídos do escopo de produção no schema 2, portanto isso **não** é um
ciclo de produção. As aplicações usam dependências comuns da biblioteca
padrão. A análise Java usa `java/src/main` como raiz selecionada, sem os
testes. A raiz Go é `go/`, incluindo `go.mod`; a exclusão de `_test.go`
fica registrada no grafo.

## Verificação reproduzível

Use checkout imutável e registre revisão exata, versões dos toolchains e
isolamento. Na raiz do repositório, após provisionar as dependências Java
aprovadas:

```sh
python3 -m unittest discover -s reference-applications -p 'test_*.py'
mvn -o -B -ntp -f reference-applications/java/pom.xml clean test
(cd reference-applications/go && GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off go test ./...)
```

Os testes Python chamam as CLIs existentes do analisador, métricas, política Go
e fitness sobre as fixtures; a saída esperada é 0. Eles não executam as
aplicações. Uma mutação isolada apenas do grafo testa um achado resolvido; ela
é intencionalmente não funcional e não é uma refatoração concluída. O Maven executa os testes funcionais Java sintéticos e uma
**asserção de fixture negativa** ArchUnit. A saída esperada é 0 porque o teste
confirma as violações conhecidas com evidência das classes; não significa
aprovação de um gate de produção. O POM usa as mesmas versões diretas fixadas
da [referência existente](../harnesses/java-architecture/README.pt-BR.md);
o provisionamento inicial pode exigir repositório aprovado, e hashes de
artefatos transitivos não são fixados. Go usa apenas a biblioteca padrão; o
comando impede download de dependências e toolchain.

Nas fixtures incluídas, o grafo Go tem duas arestas de produção,
`domain -> audit` e `storage -> domain`, nenhum ciclo, um arquivo de teste
excluído e imports `fmt` comprovados pelo inventário. As métricas do domínio
são Ca=1, Ce=1 e instabilidade=0,5. A política Go retorna 1 para o achado
observado em `domain/quote.go`, sem evidência incompleta. O grafo Java de
produção tem ciclo domínio/infraestrutura e métricas de domínio Ca=1, Ce=1 e
instabilidade=0,5. Imports do JDK continuam não resolvidos no grafo léxico;
abstractness e distance estão indisponíveis, não são zero. O ArchUnit verifica
as classes reais da referência e espera violação de fronteira e ciclo.

## Baseline sintético explícito

O exemplo POSIX grava evidências fora da aplicação. Usa data fixa **apenas
para esta reprodução sintética** e captura intencionalmente dívida conhecida.
Confirme um checkout limpo antes de usar o commit como rótulo do snapshot:

```sh
REV="$(git rev-parse HEAD)"
OUT="$(mktemp -d)"
python3 reference-applications/go/snapshot.py --snapshot "$REV" > "$OUT/go-snapshot.json"
python3 harnesses/architecture-fitness/fitness.py baseline \
  --snapshot "$OUT/go-snapshot.json" --config reference-applications/go/ratchets.json \
  > "$OUT/go-baseline-candidate.json"
# Revise o candidato e suas evidências antes de usá-lo como baseline.
python3 harnesses/architecture-fitness/fitness.py evaluate \
  --baseline "$OUT/go-baseline-candidate.json" --current "$OUT/go-snapshot.json" \
  --config reference-applications/go/ratchets.json --date 2026-12-12
```

Na fixture incluída, o comando de snapshot recebe o código 1 da CLI real de
política e registra a violação; uma fixture corrigida pode retornar 0. Falha em
caso de erro ou evidência incompleta. Registra o rótulo de
revisão fornecido, escopo explícito e identidades SHA-256 dos arquivos exatos
do analisador, inventário, métricas, política e verificador. Hashes identificam
conteúdo, mas não autenticidade. A captura retorna 0 para o candidato
explícito; a avaliação retorna 0 com o achado inalterado como `tolerated`.
Isso não significa que a violação foi corrigida. Revise e proteja baselines;
nunca os recapture ou sobrescreva silenciosamente. Aplicação real exige data
UTC confiável e proteção independente de política, ferramentas, aprovação e
proveniência; veja o [fitness harness](../harnesses/architecture-fitness/README.pt-BR.md).

Para Java, use o analisador e as métricas existentes sem política Go:

```sh
python3 plugins/dependency-analyzer/analyzer.py reference-applications/java/src/main > "$OUT/java-graph.json"
python3 plugins/architecture-metrics/metrics.py "$OUT/java-graph.json" --snapshot "$REV" > "$OUT/java-metrics.json"
```

Ambos retornam 0 para entradas válidas. Registre o SHA do checkout, versões
reais dos produtores e escopo; imports não resolvidos e limitações léxicas
permanecem na saída. ArchUnit executa separadamente como acima. Não existe
adaptador genérico de políticas Java nem ratchet por achado Java. Evidência de
check Java ausente não pode ser inferida do sucesso do baseline Go.

## Skills e tarefas futuras

Forneça a mesma revisão, fronteiras declaradas, grafo, métricas, testes e
limitações à [Architecture Review](../skills/architecture-review/SKILL.md)
ou [Modularity Analysis](../skills/modularity-analysis/SKILL.md). Use
[Architecture Decision](../skills/architecture-decision/SKILL.md) para
documentar alternativas e [Architectural Refactoring](../skills/architectural-refactoring/SKILL.md)
para propor mudanças incrementais aprovadas. São instruções de análise, não
resultados medidos de agentes. O [catálogo de tarefas](tasks.pt-BR.md) traz
trabalhos futuros limitados; as [notas de revisão](reviewer-notes.pt-BR.md)
ficam fora das entradas dos agentes.

Os exemplos executam apenas fixtures sintéticas explicitamente confiáveis.
Para projetos reais, obtenha aprovação antes de alterar e use o isolamento,
CI, especificações e controles de segurança aprovados pela plataforma. O AEK
complementa esses controles. Veja o [critério de segurança empresarial](../docs/pt-BR/enterprise-adoption-security.md)
e a [estratégia de plataforma](https://github.com/audisionunes/architecture-engineering-kit/issues/52).
