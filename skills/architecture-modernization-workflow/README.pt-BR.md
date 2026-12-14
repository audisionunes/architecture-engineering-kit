# Fluxo de modernização de arquitetura

[English](README.md)

Modos: Assess, Transform, Design e Govern. Este fluxo brownfield compõe
capacidades existentes de arquitetura, prontidão, priorização e refatoração.
Ele apoia um backlog revisado por pessoas e mudanças pequenas e sustentáveis
que preservam o comportamento de negócio. Não substitui SDD, orquestração,
permissões de execução ou segurança da plataforma hospedeira.

## Avaliação somente leitura

Comece pela [skill](SKILL.md), depois carregue o
[contrato de entrega](references/handoff-contract.md) e a
[orientação](references/modernization-guide.md) pertinente. Forneça objetivos,
requisitos, invariantes, restrições, testes existentes, desconhecidos, grafo e
métricas schema 2 e evidências das issues #44/#45. O ponto de entrada
reutiliza o verificador de modularidade, contrato de prontidão e priorizador.
Este MVP aceita um escopo não vazio de uma linguagem por avaliação; avalie
escopos mistos separadamente.

Cada relatório de prontidão e design alvo fornecido deve declarar as mesmas
restrições de negócio da entrada de modernização, com texto exato (a ordem não
importa). Restrições alteradas ou ausentes exigem revisão e atualização dos
artefatos de prontidão/priorização e design; divergências são rejeitadas mesmo
com rótulos de aprovação. Texto igual não comprova compatibilidade semântica.
Execute o avaliador somente leitura com:

~~~sh
python3 skills/architecture-modernization-workflow/assess.py --input INPUT.json
~~~

Saída 0 significa que um relatório de planejamento foi produzido; 2 indica
entrada inválida, incompleta ou incompatível. O relatório contém identidades,
prontidão, candidatos bloqueados/adiados e ordenados, design alvo,
alternativas, riscos, decisões, plano ordenado, aprovações e verificações
esperadas. Resultados funcionais e arquiteturais reais estão em `not_run`;
comportamento está `not_verified`. Proveniência, adequação semântica e
rótulos de aprovação exigem verificação independente. O comando não lê
arquivos do alvo, não executa build ou código e não modifica a aplicação.

Um [artefato AEK-031](../architecture-design-workflow/references/artifact-contract.md)
ou design equivalente pode ser fornecido com avaliação de aplicabilidade do
usuário. Linguagem, IDs/textos de requisitos e restrições de negócio devem
corresponder. A verificação estrutural não comprova adequação semântica.
Também é possível começar sem design alvo e registrar essa lacuna. Compare
manter, melhoria local e alternativa maior quando pertinente; nenhum estilo é
obrigatório.

Para um exemplo sintético **somente de planejamento**:

~~~sh
MODERNIZATION_EVIDENCE_DIR="$(mktemp -d)"
python3 skills/architecture-modernization-workflow/evaluations/example_input.py --language go > "$MODERNIZATION_EVIDENCE_DIR/input.json"
python3 skills/architecture-modernization-workflow/assess.py --input "$MODERNIZATION_EVIDENCE_DIR/input.json" > "$MODERNIZATION_EVIDENCE_DIR/report.json"
python3 -m unittest discover -s skills/architecture-modernization-workflow/evaluations -p 'test_*.py'
~~~

Use `--language java` para a referência Java. O gerador chama produtores de
leitura existentes nas referências sintéticas; estimativas ordinais e
confirmações do usuário são premissas da fixture, não ROI medido, aprovação
comprovada ou evidência de produção. O planejamento nunca modifica o alvo.
Aprovação humana do plano e aprovação separada da execução são necessárias
antes de mudar ou compilar uma aplicação alvo. Mesmo com rótulos de aprovação
fornecidos, a avaliação não executa o plano.

## Demonstração sintética explícita

Somente após autorizar explicitamente a execução dos exemplos sintéticos fixos
em isolamento aprovado e revisar a expectativa de baseline Go registrada:

~~~sh
MODERNIZATION_REPORT_DIR="$(mktemp -d)"
python3 skills/architecture-modernization-workflow/evaluations/reviewer/verify_synthetic.py --language java --approve-synthetic > "$MODERNIZATION_REPORT_DIR/java.json"
python3 skills/architecture-modernization-workflow/evaluations/reviewer/verify_synthetic.py --language go --approve-synthetic --review-baseline > "$MODERNIZATION_REPORT_DIR/go.json"
~~~

Os scripts não aceitam caminho de alvo. Copiam somente arquivos fixos das
referências #27 para diretórios temporários, executam os testes funcionais
originais antes e depois de uma pequena refatoração e conferem que os arquivos
de teste continuam iguais. Registram identidades de conteúdo, hashes dos
produtores, versões dos toolchains, métricas e resultados reais em JSON.
Introduzem regressões funcionais e arquiteturais deliberadas nas cópias e
exigem diagnósticos bloqueantes. O caminho Go exige a declaração separada
`--review-baseline`, compara o achado com a
[expectativa sintética registrada](evaluations/reviewer/go-baseline-expectation.json),
captura um baseline temporário, verifica resolução, bloqueia nova violação e
mantém evidência desconhecida como incompleta. A opção é declaração do usuário,
não aprovação humana autenticada. Não há recaptura ou flexibilização
silenciosa do baseline. Datas fixas servem apenas ao teste sintético; aplicação
real exige relógio UTC confiável e proteção independente de aprovações e
baseline.

Java executa a suíte funcional inalterada e o teste original que **espera**
violações legadas antes da mudança, depois uma regra ArchUnit separada que
passa nas classes melhoradas. A asserção negativa legada não é um gate de
arquitetura aprovado. Métricas Java de fonte são léxicas; ratchets Java por
achado e execução genérica de políticas estão indisponíveis. Go usa
`GOPROXY=off`, `GOSUMDB=off`, `GOTOOLCHAIN=local` e `GOWORK=off`.
Java 17 e Maven exigem provisionamento aprovado; hashes transitivos não estão
fixados. Nenhuma aplicação alvo real é executada.

O exemplo Java mantém o formatador público original de infraestrutura por
compatibilidade e duplica sua implementação no domínio para remover a
dependência proibida. Essa duplicação permanece como dívida de design, não
como recomendação de refatoração para produção.

A implementação da demonstração está em `evaluations/reviewer/`. **Exclua
esse diretório e seu conteúdo das futuras entradas de benchmark visíveis a
agentes.** Contexto com o repositório inteiro pode expô-lo; cabe à plataforma
selecionar as entradas. Consulte o [protocolo de avaliação](evaluations/README.pt-BR.md).
Os testes sintéticos não comprovam comportamento de produção, desempenho,
ROI financeiro ou eficácia de modelos.

Use o [critério de segurança empresarial](../../docs/pt-BR/enterprise-adoption-security.md),
isolamento aprovado, autorização explícita e proveniência confiável em projetos
reais. O AEK não substitui os controles da organização.
