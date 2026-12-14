# Fluxo de design de arquitetura

[English](README.md)

Modos: Design, Assess, Transform e Govern. Este fluxo leve transforma
requisitos e restrições fornecidos em uma proposta arquitetural revisável.
Análise de características e design de componentes estão integrados; não há
skill separada obrigatória nem substituição de SDD, orquestração ou runtime.
Leia a [skill](SKILL.md), depois o [contrato do artefato](references/artifact-contract.md)
e apenas a [orientação de design](references/design-guide.md) pertinente.

O planejamento é somente leitura. Registre objetivos, requisitos funcionais,
invariantes, restrições, premissas de carga e desconhecidos. Derive e priorize
características com aceitação e viabilidade de verificação, compare
alternativas pertinentes e rastreie responsabilidades, posse de dados, regras
de dependência, contratos, ADRs propostos, riscos e verificações. Não invente
SLOs numéricos nem presuma um estilo. Recomendações ordenadas não são
autorização. O artefato versionado pode ser fornecido à #40, que também poderá
aceitar artefatos equivalentes e continua utilizável de forma independente.
Veja o [fluxo de modernização](../architecture-modernization-workflow/README.pt-BR.md).

## Revisar as propostas sintéticas

O [brief](examples/brief.md), a [proposta com dois pacotes](examples/design.json)
e a [alternativa com um componente](examples/alternative-design.json) são
entradas sintéticas. Ambas comparam as mesmas opções plausíveis e selecionam
designs diferentes para ilustrar trade-offs contextuais, não uma regra
universal. Nenhuma afirma carga de produção ou desempenho medido.

~~~sh
python3 skills/architecture-design-workflow/validate_design.py skills/architecture-design-workflow/examples/design.json
python3 skills/architecture-design-workflow/validate_design.py skills/architecture-design-workflow/examples/alternative-design.json
python3 -m unittest discover -s skills/architecture-design-workflow/evaluations -p 'test_*.py'
~~~

O validador retorna 0 para artefatos estruturalmente válidos e 2 para entrada
ausente, inválida ou não suportada. Verifica referências e campos, mas não
comprova fonte, afirmação, aprovação ou arquitetura. Em particular, citar uma
fonte irrelevante não comprova uma afirmação. Confira evidências, revisão e
restrições independentemente. Validador e testes do artefato não executam
código ou build do alvo.

## Geração sintética explicitamente autorizada

O gerador suporta **somente** o design sintético incorporado de dois pacotes
para títulos, em Java ou Go; não é gerador genérico. Não executa o código
gerado nem captura baseline de fitness. Exige Python 3.9 ou posterior e a opção explícita
`--approve-synthetic` e um design com `approval.status: approved` e
referência de aprovação não vazia. O campo é uma declaração do usuário, não
uma aprovação autenticada independentemente.

Depois de autorização explícita de uma pessoa para este exemplo sintético,
copie a proposta para fora do alvo e registre manualmente a aprovação e sua
referência no objeto `approval`. O destino deve ser um diretório absoluto
**novo**, fora de um checkout Git; o pai deve existir e nenhum ancestral pode
ser link simbólico ou junction. Destinos existentes nunca são sobrescritos.
Após revisar e atualizar a cópia aprovada:

~~~sh
DESIGN_SANDBOX="$(mktemp -d)"
DESIGN_SANDBOX="$(cd "$DESIGN_SANDBOX" && pwd -P)"
cp skills/architecture-design-workflow/examples/design.json "$DESIGN_SANDBOX/approved.json"
# Após autorização explícita, registre o status aprovado e a referência nessa cópia.
python3 skills/architecture-design-workflow/scaffold.py --language go --design "$DESIGN_SANDBOX/approved.json" --destination "$DESIGN_SANDBOX/generated-go" --approve-synthetic
~~~

Use `--language java` e outro destino novo para Java. O comando retorna 0 em
sucesso e 2 em recusa ou erro. Uma falha de I/O após a criação pode deixar um
diretório novo parcial; inspecione-o antes de limpar. As verificações de
filesystem não eliminam todas as corridas: use ambiente isolado aprovado sem
escritores não confiáveis concorrentes, conforme o
[critério de segurança empresarial](../../docs/pt-BR/enterprise-adoption-security.md).

Cada exemplo gerado inclui ADR proposto e testes funcionais. Java usa as
versões ArchUnit/JUnit do harness existente e verifica direção e ciclo. Go usa
grafos de produção schema 2, política de fronteira explícita e os contratos de
política e fitness existentes. Consulte o README gerado e a
[documentação de fitness](../../harnesses/architecture-fitness/README.pt-BR.md).
Nenhum baseline é criado ou flexibilizado silenciosamente; captura e revisão
são explícitas. Para aplicação real use relógio UTC confiável; datas fixas dos
exemplos servem apenas à reprodução sintética. Ratchet por achado Java e
adaptador genérico de políticas Java permanecem indisponíveis.

## Verificação sintética reproduzível

Os comandos abaixo executam explicitamente apenas código sintético gerado em
diretórios temporários, incluindo falhas funcionais e arquiteturais esperadas.
Execute somente em isolamento aprovado:

~~~sh
python3 skills/architecture-design-workflow/evaluations/verify_scaffolds.py --language java
python3 skills/architecture-design-workflow/evaluations/verify_scaffolds.py --language go
~~~

Java exige Java 17, Maven e dependências aprovadas já provisionadas; o POM
reutiliza versões diretas do harness existente, sem hashes transitivos
fixados. Go usa a biblioteca padrão e o teste desativa downloads de
dependências e toolchain. A suíte unitária também chama as CLIs reais de
análise, política, métricas e fitness com baseline sintético temporário
capturado explicitamente e verifica uma aresta proibida. Os testes não
comprovam conformidade de projeto real nem eficácia de modelo. Veja o
[protocolo de avaliação](evaluations/README.pt-BR.md).

O raciocínio é informado por Richards e Ford, *Fundamentals of Software
Architecture*, segunda edição, capítulos 2, 4–5, 8, 19, 21 e 27. Schema,
scaffold fixo e regras são escolhas originais do AEK, não texto ou orientação
numérica reproduzidos do livro.
