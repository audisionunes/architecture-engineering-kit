# ROI de melhorias arquiteturais

[English](README.md)

Modos: Assess, Design, Transform e Govern. Esta extensão original do AEK ajuda
pessoas a ordenar candidatos limitados de melhoria a partir de relatórios de
prontidão e evidências de tarefas fornecidos. O resultado é orientação
direcional, não ROI financeiro ou produtividade medidos nem mudança
automática. Use a [skill](SKILL.md), depois carregue o
[contrato](references/contract.md) e, quando útil, o
[guia de decisão](references/decision-guide.md).

A ferramenta reutiliza o [validador do relatório de prontidão](../agentic-readiness/references/report-contract.md)
e IDs estáveis de achados. Cada estimativa exige justificativa e referência de
evidência; valores desconhecidos não são preenchidos. Validação ou hash não
autentica relatório, revisão, aprovação ou veracidade de um julgamento. Quem
fornece os dados deve confirmar proveniência e comparabilidade separadamente.
Vetos de segurança ou negócio, dependências pendentes e trabalho irreversível
são bloqueados; evidência ausente ou incompatível e dados desconhecidos são
adiados. Risco, reversibilidade, verificação, experimento e opções de
manter/adiar continuam visíveis.

A heurística associa baixo, médio e alto a 1, 2 e 3 e calcula
`(impacto × frequência × confiança) / esforço` como fração exata para
candidatos elegíveis. São categorias ordinais, não medições com intervalos
iguais. Empates compartilham posição; verifique a sensibilidade a estimativas
alternativas plausíveis. Comparar repositórios exige escopo de tarefa
comparável confirmado por quem fornece os dados e fluxo, propósito, restrições
e convenção declarados idênticos. Caso contrário, o resultado separa grupos.
Um rótulo comum ou pontuação não comprova comparabilidade.

## Reproduzir o exemplo sintético

Na raiz do repositório:

```sh
ROI_EXAMPLE_DIR="$(mktemp -d)"
python3 skills/architecture-improvement-roi/evaluations/example_input.py > "$ROI_EXAMPLE_DIR/input.json"
python3 skills/architecture-improvement-roi/prioritize.py --input "$ROI_EXAMPLE_DIR/input.json" > "$ROI_EXAMPLE_DIR/backlog.json"
python3 -m unittest discover -s skills/architecture-improvement-roi/evaluations -p 'test_*.py'
```

O gerador chama analisador, métricas e verificador existentes em modo de
leitura nas aplicações de referência Java e Go. As duas estimativas e
confirmações do usuário são **entradas fictícias do cenário**, descritas na
[evidência de tarefa](evaluations/fixtures/task-evidence.md), não frequência
observada, aprovação ou ganho medido. O exemplo ordena `GO-EXAMPLE` antes de
`JAVA-EXAMPLE` sob essas premissas; não estabelece prioridade real. Os
testes cobrem empates, sensibilidade, bloqueios/adiamentos, ausência de
candidatos, separação de escopos e entradas inválidas. Nenhum modelo é avaliado.

A CLI retorna 0 quando gera o relatório, mesmo se todos os candidatos
estiverem bloqueados ou adiados; isso não é aprovação de CI. Entrada inválida,
chaves duplicadas, schema não suportado ou limite de tamanho retornam 2 sem
JSON parcial. Lista vazia produz `no_candidates: true`, sem provar que não
existem melhorias. Consulte o [contrato](references/contract.md) para campos,
limites e posições nulas.

## Escopo e segurança

Use apenas evidências autorizadas e isolamento aprovado. A ferramenta lê um
arquivo JSON e não varre nem executa repositórios alvo. Não execute builds ou
hooks do alvo sem permissão; obtenha aprovação explícita antes de alterar uma
aplicação e preserve comportamento, contratos e dados. Não exige serviço pago,
rede, novo runtime ou fluxo SDD. A plataforma hospedeira controla
orquestração, permissões e segurança ([#52](https://github.com/audisionunes/architecture-engineering-kit/issues/52),
[#53](../../docs/pt-BR/enterprise-adoption-security.md)).

A ferramenta não determina se justificativas, aprovações, proveniência dos
grafos ou escopos comparáveis são verdadeiros. Não produz ROI ou produtividade
de agentes medidos; resultados reais exigem experimento separado (#46).
