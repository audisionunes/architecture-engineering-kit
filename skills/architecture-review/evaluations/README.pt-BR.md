# Avaliação

[English](README.md)

Quatro casos sintéticos estáticos: Java e Go, cada um com uma violação de dependência de domínio e um caso correto. A pontuação compara categoria, caminho e linha exatos; não mede severidade, raciocínio ou todas as descobertas válidas. A amostra é pequena e não comprova eficácia geral.

1. Exponha apenas o escopo e a política do caso a uma sessão nova do agente; nunca exponha cases.json, outros casos ou respostas esperadas. Registre modelo, versão, configurações e permissões.
2. Use o prompt baseline em inglês descrito no README canônico. No grupo com skill, acrescente SKILL.md e review-guide.md; mantenha as demais condições iguais.
3. Repita cada grupo pelo menos três vezes, alternando a ordem, preservando saídas brutas e normalizando apenas o envelope JSON. Registre respostas inválidas separadamente.
4. Salve um arquivo de previsões por execução, com os quatro IDs de caso e arrays de achados. Compare precisão, recall, taxa de respostas inválidas e variação; registre custos quando aplicável.

```sh
python3 skills/architecture-review/evaluations/evaluate.py --self-test
python3 skills/architecture-review/evaluations/evaluate.py --predictions predictions.json
```

Nenhuma execução de modelo ou resultado de desempenho está incluído. O autoteste verifica referências das fixtures e comportamento do cálculo, não compila Java ou Go. Não exponha as respostas esperadas ao agente avaliado.
