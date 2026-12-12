# Análise de modularidade

[English](README.md)

Modos: Assess, Design. Peça ao agente que leia [SKILL.md](SKILL.md), forneça evidências autorizadas e descreva as restrições de negócio. A skill usa artefatos existentes de dependências e métricas e não executa nem altera código alvo sem autorização.

Consulte o [guia](references/modularity-guide.pt-BR.md), os [cenários sintéticos](examples/README.pt-BR.md) e o [protocolo de avaliação](evaluations/README.pt-BR.md). Execute `python3 skills/modularity-analysis/evaluations/evaluate.py --self-test` localmente com Python 3. O avaliador verifica propriedades rotuladas da saída e não executa um modelo.

Verifique os vínculos dos artefatos com `python3 skills/modularity-analysis/verify_evidence.py graph.json metrics.json --snapshot REV --graph-scope ESCOPO --metrics-scope ESCOPO`. O sucesso compara rótulos e vínculos. Verifique independentemente o snapshot, os registros de escopo e o produtor das métricas. Execute os testes com `python3 -m unittest discover -s skills/modularity-analysis -p 'test_*.py'`.

O helper exige grafo e métricas schema 2 com escopo Go de produção; artefatos schema 1 são incompatíveis e precisam ser regenerados. Confirme independentemente o escopo declarado.
