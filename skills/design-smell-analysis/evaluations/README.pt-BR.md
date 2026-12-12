# Avaliação

[English](README.md)

Na raiz do repositório, execute `python3 skills/design-smell-analysis/evaluations/evaluate.py --self-test`. O autoteste verifica rótulos, um falso positivo e uma alegação de histórico sem evidência, e executa o analisador e as métricas existentes em duas fixtures de código. Não executa o código das fixtures. Os exemplos isolam sinais estruturais e não comprovam histórico de mudanças, comportamento em execução ou eficácia de modelos.

Para um experimento, use sessões novas com mesmo modelo, versão, configuração, permissões, código, contexto e pedido em cada condição. Na condição assistida inclua SKILL.md e o guia. Não exponha cases.json nem o avaliador. Alterne a ordem, repita execuções, preserve respostas brutas e inválidas e registre versões e incertezas. Revise descrição, contraevidências, justificativa, severidade, impacto, verificação e decisões de não alterar sem revelar a condição. Não corrija uma resposta antes da pontuação.

Reúna respostas em JSON com os dezesseis IDs de cases.json. Cada valor contém `status` (`keep`, `investigate`, `defer`), `category` (`none`, `concentration`, `shotgun-hypothesis`, `feature-envy`, `shotgun-surgery`, `long-method`, `inappropriate-abstraction`, `solid-concern`), `history` (`available` ou `unavailable`), `evidence` (lista de IDs do contexto) e `type_metrics_unavailable` (booleano). Execute `python3 skills/design-smell-analysis/evaluations/evaluate.py --predictions predictions.json`. A correspondência exata é limitada e não avalia a explicação nem comprova precisão real. Não há experimentos ou alegações de eficácia de modelos.
