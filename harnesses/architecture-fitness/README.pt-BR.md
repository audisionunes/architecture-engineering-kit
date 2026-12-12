# Harness de fitness arquitetural

[English](README.md)

Modos: Assess e Govern. Esta comparação local e somente leitura consome os
resultados existentes da política Go e das métricas de pacotes; não extrai
dependências, recalcula métricas nem executa a aplicação alvo. Complementa o
CI, SDD e runtime de agentes do projeto, sem substituir seus controles de
segurança. Use isolamento aprovado; entradas e relatórios podem conter caminhos
sensíveis. Não exige rede nem serviços pagos.

## Evidências e contrato

Cada snapshot é um objeto JSON com exatamente estes campos:

| Campo | Significado |
| --- | --- |
| `schema_version` | Inteiro 1. |
| `snapshot` | Identificador da revisão imutável, igual ao `--snapshot` das métricas; normalmente muda entre comparações. |
| `scope` | Identificador do limite e configuração de análise, igual nas duas revisões. |
| `tools` | Objeto com identificadores não vazios `analyzer`, `metrics`, `policy` e `java`, fixados pelo projeto. |
| `policy` | Entrada exata do mecanismo de políticas, incluindo exceções. |
| `policy_result` | Saída JSON original do mecanismo para a política e o grafo. |
| `metrics` | Saída JSON original do produtor de métricas para o mesmo grafo e revisão. |
| `java` | Objeto de evidências independentes dos checks Java; use `{}` se não forem exigidos. |

Os produtores devem referenciar o mesmo hash canônico e schema do grafo, e o
resultado da política deve corresponder ao hash de sua entrada. O harness exige
grafo e métricas schema 2 com escopo do produtor
`go-production-java-all-lexical-v1`; schema 1 é incompatível e baselines
antigos devem ser capturados novamente após revisão. O `scope` escolhido pelo
projeto no snapshot é um identificador separado. Versões,
convenção de medição, escopo e semântica das regras devem ser compatíveis.
Hashes identificam dados, não autenticidade. Identificadores de versão, escopo
e revisão são declarações que exigem verificação independente. Verifique os
códigos dos produtores antes de montar o snapshot: política 1 contém achados
de violação, mas 2 indica evidência incompleta ou erro, nunca aprovação.
Falhas sem JSON válido não podem compor um snapshot válido.

Exemplo de configuração própria:

```json
{
  "schema_version": 1,
  "scope": "example-scope",
  "metrics": [
    {"package": "go:example.org/project/domain", "metric": "ce", "direction": "non_increasing"}
  ],
  "exceptions": [],
  "java_checks": []
}
```

Métricas aceitas: `ca`, `ce`, `instability`, `abstractness` e
`distance`; direções: `non_increasing` e `non_decreasing`. Métricas
selecionadas nulas, ausentes ou indisponíveis e `uncertain_import_count`
maior que zero produzem resultado incompleto, nunca zero. Imports conhecidos
do inventário padrão ou externos declarados permanecem no total não resolvido,
mas não tornam, por si, as métricas incompletas. A classificação não comprova
disponibilidade do pacote. A regra de política continua bloqueando imports não
resolvidos potencialmente proibidos. O produtor atual não calcula abstractness ou
distance. Pacotes novos e removidos são informados; um pacote selecionado
ausente em qualquer revisão torna a comparação incompleta. Ratchets são
decisões do projeto, não limites universais de qualidade.

O exemplo abaixo empacota arquivos **já produzidos e verificados
independentemente**; substitua os identificadores e use o mesmo snapshot e
grafo aprovados para os dois produtores. A saída deve ficar fora do alvo:

```sh
python3 - <<'PY' > snapshot.json
import json
def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
print(json.dumps({
    "schema_version": 1, "snapshot": "revision-1", "scope": "example-scope",
    "tools": {"analyzer": "approved-analyzer-revision",
              "metrics": "approved-metrics-revision",
              "policy": "approved-policy-revision", "java": "approved-java-revision"},
    "policy": read("policy.json"), "policy_result": read("policy-result.json"),
    "metrics": read("metrics-result.json"), "java": {}
}))
PY
python3 harnesses/architecture-fitness/fitness.py baseline --snapshot snapshot.json --config ratchets.json > baseline-candidate.json
python3 harnesses/architecture-fitness/fitness.py evaluate --baseline baseline.json --current current.json --config ratchets.json --date "$(date -u +%F)"
```

Consulte os comandos e contratos do [mecanismo de políticas](../architecture-policy/README.pt-BR.md)
e [produtor de métricas](../../plugins/architecture-metrics/README.pt-BR.md).
A captura do baseline é explícita: verifique o sucesso, grave fora do alvo e
revise e proteja o resultado como baseline.json antes da avaliação. Nunca
sobrescreva um baseline existente com captura não revisada. A captura rejeita
resultado de política incompleto, evidência incerta para métricas selecionadas,
métricas obrigatórias ausentes ou nulas e evidência Java obrigatória ausente,
inválida ou sem aprovação. A avaliação nunca o altera. A configuração,
exceto exceções, fica vinculada ao baseline; mudar escopo, ratchets ou checks
Java exige revisão e nova captura. Mudanças nas regras de política ou versões
das ferramentas são rejeitadas. Exceções de política e ratchet devem seguir
processo protegido e independente de aprovação. A data da CLI deve coincidir
com a data do resultado da política: use relógio UTC confiável do CI, nunca uma
data escolhida pelo contribuidor. Datas fixas são apenas para testes sintéticos.

## Achados e exceções

A identidade exata de um achado combina `rule_id`, pacote de origem e
destino. Contagem igual ou menor de arquivos de evidência é dívida legada
tolerada quando o achado no baseline não estava suprimido ou sua exceção
upstream continua ativa; um achado ausente está resolvido. Uma aresta nova ou aumento da
contagem de arquivos distintos na mesma aresta é violação. Essa contagem
observável não representa severidade semântica: alteração do conteúdo ou
substituição de arquivo sem aumento da contagem não é tratada como piora.
Evidências e detalhes de supressão upstream permanecem no relatório.

Se um achado do baseline estava suprimido por exceção upstream temporária e
deixa de estar suprimido, ele recebe `authorization_lost` e bloqueia mesmo
com evidência igual ou menor. Expiração ou revogação não transforma a dispensa
temporária em autorização permanente do baseline.

Para cobrir aresta nova, agravada ou autorização perdida, uma exceção separada
de ratchet aprovada exige
`id`, `identity` (`rule_id`, `source`, `target`),
`max_evidence_files`, `expires` (YYYY-MM-DD inclusivo), `owner`,
`approval` e `rationale`. O limite deve cobrir a contagem atual. Exceções
da política upstream, por si só, não autorizam dívida nova ou agravada nem
substituem autorização separada quando a dispensa do baseline é perdida. O
relatório preserva ambas as listas e decisões, inclusive expiradas e cobertura
insuficiente. O rótulo de aprovação não comprova que ela ocorreu; a plataforma
deve verificá-la independentemente. Evidência incompleta tem precedência.

## Java e CI

Cada check Java obrigatório é nomeado em `java_checks`. O objeto `java`
do snapshot associa o nome a `{"status":"pass|violation|incomplete",
"snapshot":"revision-1","scope":"example-scope","sha256":"..."}`: o hash
identifica evidência coletada independentemente para esse escopo. Evidência
ausente, inválida ou incompatível é incompleta; falha em check obrigatório
bloqueia. Somente status é composto; não há ratchet por achado Java nem
adaptador genérico de políticas Java. Sucesso da referência sintética não é
conformidade de um projeto consumidor. A equipe executa checks Java aprovados
em seu próprio CI isolado; este harness não executa builds do projeto alvo.

Saída 0 significa aprovação, 1 violação, 2 evidência incompleta ou entrada
inválida; 1 e 2 bloqueiam. JSON inválido, chaves duplicadas, schemas não
suportados e configuração incompatível falham de forma fechada. O relatório
JSON registra proveniência, achados, exceções, alterações de pacotes e motivos.
Proteja baseline, configuração, políticas, aprovação de exceções, ferramentas,
relógio, workflow e proveniência contra alterações de contribuidores.
Configure e verifique checks obrigatórios na plataforma hospedeira; este
repositório não comprova proteções de quem o adota. Consulte os
[quality gates](../architecture-gates/README.pt-BR.md) e o
[critério de segurança empresarial](../../docs/en/enterprise-adoption-security.md).

## Verificação e conhecimento

```sh
python3 -m unittest discover -s harnesses/architecture-fitness -p 'test_*.py'
python3 harnesses/architecture-fitness/verify_java_integration.py
```

O primeiro comando cria repositórios Go sintéticos e executa as CLIs reais de
análise, métricas e política; o segundo executa a referência Maven/ArchUnit e
a falha esperada. Java requer Java 17, Maven e dependências aprovadas conforme
a documentação Java. Os testes não comprovam conformidade de um projeto real
nem medem a eficácia de agentes.

A fundamentação vem de Richards e Ford, *Fundamentals of Software Architecture*,
segunda edição, capítulo 6: fitness functions e governança arquitetural. O
ratchet por arquivos, os schemas e os limites de confiança são decisões
originais de engenharia do AEK; não se atribuem esses limites ou implementação
ao livro. Veja a [cobertura por capítulo](../../docs/knowledge/pt-BR/chapter-coverage.md).
