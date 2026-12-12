# Avaliação

[English](README.md)

Na raiz do repositório, execute:

```sh
python3 skills/domain-boundary-review/evaluations/evaluate.py --self-test
python3 skills/domain-boundary-review/evaluations/evaluate.py --predictions predictions.json
```

## Protocolo

1. Em cada sessão, forneça somente a [política da fixture](../examples/README.pt-BR.md), o trecho relevante com linhas numeradas e o contrato JSON abaixo. Preserve o caminho original do trecho. Mantenha `cases.json` e as respostas esperadas fora da sessão.
2. No grupo de referência, solicite a revisão com a política e o contrato JSON. No grupo assistido, use o mesmo pedido e acrescente [SKILL.md](../SKILL.md) e o [guia](../references/boundary-guide.pt-BR.md). Use sessões novas, mantenha fixos modelo, versão, parâmetros, permissões e entrada, e alterne a ordem dos grupos em repetições pareadas.
3. Preserve a resposta original e registre JSON inválido em separado. Pontue as respostas válidas sem corrigi-las. Compare verdadeiros positivos, falsos positivos e falsos negativos por caso e por grupo. Revise a justificativa e a correção proposta sem revelar o grupo ao avaliador humano.

## Contrato JSON

Agrupe as respostas sob as chaves `java-good`, `java-bad`, `go-good` e `go-bad`. Cada valor é uma lista de violações confirmadas. Use uma lista vazia quando não houver violação comprovada. Cada item exige `category` (`data-ownership` para violações das regras das fixtures), `rule` (ID da regra), `path` (relativo ao diretório da skill, com barras normais) e `line` (linha da evidência, a partir de 1). Cite a linha da instrução SQL ao relatar acesso direto. Entregue riscos e questões em separado para revisão humana.

O comparador usa correspondência exata. Uma linha incorreta pode gerar um falso positivo e um falso negativo. Duplicatas contam como falsos positivos. A precisão e a revocação são `null` quando o denominador é zero. O autoteste verifica as fixtures e a contagem. Ele não executa modelos nem mede a qualidade da explicação. Quatro trechos sintéticos oferecem cobertura limitada e este repositório não inclui resultados experimentais.
