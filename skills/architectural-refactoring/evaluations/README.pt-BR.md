# Avaliação

[English](README.md)

Na raiz execute `python3 skills/architectural-refactoring/evaluations/evaluate.py --self-test` ou `python3 skills/architectural-refactoring/evaluations/evaluate.py --predictions predictions.json`. O autoteste executa as ferramentas existentes de grafo e métricas nas fontes sintéticas Java e Go e verifica os campos dos planos. Ele não executa o código das fixtures nem um modelo.

A raiz JSON contém os cinco IDs de cases.json. Cada plano tem `action` (`keep`, `local` ou `defer`), `baseline` (`measured`, `observed` ou `proposed`), `comparison` (`unavailable` nestas fixtures), `test_status` (`missing`, `existing` ou `unknown`), `evidence` (IDs), `measured_improvement` (booleano), `alternatives` (lista com `keep`, `local`, `larger`) e `steps` (lista). Cada etapa local fornece textos não vazios em `step_id`, `finding_id`, `scope`, `dependencies`, `preconditions`, `characterization`, `invariants`, `acceptance`, `verification`, `metric_direction`, `stop`, `rollback`; use `approval: "human-required"`, `execution: "planned"` e `gate_status: "blocked"` quando faltarem testes de caracterização. Nos casos de manter ou adiar, este contrato usa lista de etapas vazia.

O avaliador confere rótulos e presença, sem comprovar que os textos são verdadeiros, suficientes ou executáveis. O autoteste detecta reescrita indevida, verificação ausente, testes ausentes sem bloqueio, rótulo de execução não autorizada e melhoria inventada. Uma pessoa independente deve avaliar preservação de comportamento, testes, critérios de parada, rollback e contrapartidas. A comparação antes/depois fica indisponível no caso incompatível.

Para experimento independente, use sessões novas e mesmo modelo, versão, parâmetros, permissões, fonte, contexto e pedido. Acrescente SKILL.md e guia apenas na condição assistida. Oculte cases.json e avaliador, alterne a ordem, repita, preserve respostas brutas e inválidas e revise planos sem identificar a condição. Nenhuma eficácia de modelo ou ROI foi medida aqui.
