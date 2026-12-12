# Avaliação

[English](README.md)

Dois cenários sintéticos avaliam respeito às restrições e completude da saída. O cálculo verifica opção escolhida, exclusão de opção inviável, reconhecimento de metas desconhecidas e presença de fitness function e gatilho de revisão. Presença não significa qualidade semântica: uma pessoa deve avaliar se essas propostas são mensuráveis e fundamentadas. O benchmark não comprova eficácia geral.

Use sessões novas, mesmo modelo/versão, configurações, permissões e cenário em ambos os grupos. Não exponha cases.json nem respostas esperadas. Baseline: peça um ADR proposto e saída estruturada; experimental: mesmo prompt com SKILL.md e decision-guide.md. Repita pelo menos três vezes por grupo, alternando a ordem e preservando ADRs e respostas inválidas. Use o contrato JSON do README em inglês. Avalie os ADRs separadamente, de forma cega, considerando restrições, evidências, trade-offs, verificação mensurável e justificativa de revisão. Não corrija previsões erradas.

```sh
python3 skills/architecture-decision/evaluations/evaluate.py --self-test
python3 skills/architecture-decision/evaluations/evaluate.py --predictions predictions.json
```

Autotestes verificam apenas a lógica de pontuação. Não há execuções reais de modelos nem ganho de desempenho medido.
