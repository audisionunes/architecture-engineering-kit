# Avaliação

[English](README.md)

Na raiz do repositório, execute `python3 skills/modularity-analysis/evaluations/evaluate.py --self-test` ou `python3 skills/modularity-analysis/evaluations/evaluate.py --predictions predictions.json`. Não são necessários rede ou serviços pagos.

Para cada um dos dez IDs dos cenários em `examples/`, forneça um objeto com `action` (`keep`, `incremental` ou `defer`), `provenance` (`verified`, `mismatch` ou `unverified`), `runtime` (`available` ou `unavailable`), `connascence` (`static`, `dynamic` ou `unknown`), `evidence` (lista dos IDs citados) e `type_metrics_unavailable` (booleano). Cada ação descreve o próximo passo proporcional e não autoriza alterações. A raiz do JSON contém os dez IDs. O avaliador verifica rótulos e IDs exatos. Evidência faltante ou adicional reprova essa verificação.

Para comparar referência e uso da skill, use sessões novas com o mesmo modelo, versão, parâmetros, permissões, cenário e contrato JSON. Forneça o mesmo pedido nas duas condições e acrescente SKILL.md e o guia na condição assistida. Não exponha cases.json ou o avaliador. Alterne a ordem, repita as execuções, preserve respostas brutas e inválidas e relate-as separadamente. Uma pessoa sem acesso à identificação da condição deve revisar raciocínio, connascence, severidade, contrapartidas, verificação e propostas. Rótulos corretos não comprovam raciocínio adequado. Os pequenos cenários sintéticos e autotestes não medem eficácia de modelos.
