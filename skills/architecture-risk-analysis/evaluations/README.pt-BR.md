# Avaliação

[English](README.md)

Execute na raiz do repositório com Python 3 e sua biblioteca padrão:

```sh
python3 skills/architecture-risk-analysis/evaluations/evaluate.py --self-test
python3 skills/architecture-risk-analysis/evaluations/evaluate.py --predictions predictions.json
```

O JSON de previsões deve conter exatamente as chaves `java` e `go`. Cada valor é uma lista de entradas de risco. Cada entrada contém `id` (ID do cenário), `impact`, `likelihood`, `confidence`, `evidence` (lista de IDs de evidências), `mitigation` e `verification` (textos não vazios). Use `low`, `moderate`, `high` ou `unknown` para impacto e probabilidade. Use `low`, `moderate` ou `high` para confiança. O avaliador informa os resultados por cenário. Em modo de pontuação, verificações reprovadas são registradas no JSON. Entradas inválidas resultam em código de saída diferente de zero.

Em sessões novas, compare um pedido explícito de registro e JSON com o mesmo pedido acompanhado da skill, matriz e template. Mantenha fixos modelo, versão, parâmetros, permissões e cenário. Mostre apenas o cenário correspondente e o contrato JSON, nunca `cases.json`. Alterne a ordem dos grupos, repita as execuções e preserve as saídas brutas e inválidas.

O avaliador verifica o conjunto de IDs, as classificações esperadas, os IDs das evidências e a presença dos textos. A revisão humana deve verificar se a justificativa, a mitigação e o teste proposto são pertinentes. Os dois cenários já rotulados são úteis para reproduzir o teste, com cobertura limitada. Os autotestes validam o avaliador. Este repositório não apresenta resultados experimentais de modelos.
