# Análise de problemas de design

[English](README.md)

Modos: Assess, Design. Peça ao agente que leia [SKILL.md](SKILL.md), o [guia](references/smell-guide.pt-BR.md), código autorizado e restrições do projeto. A skill propõe avaliações proporcionais sem alterar o alvo. Use controles aprovados conforme o [critério de segurança](../../docs/pt-BR/enterprise-adoption-security.md).

As [fixtures sintéticas](examples/context.pt-BR.md) e o [protocolo de avaliação](evaluations/README.pt-BR.md) são reproduzíveis localmente. Na raiz do repositório, execute `python3 skills/design-smell-analysis/evaluations/evaluate.py --self-test` com Python 3. O teste chama o analisador de dependências e as métricas existentes em arquivos sintéticos e verifica a contagem do avaliador. Ele não executa um modelo.
