# Skill de revisão arquitetural

[English](README.md)

Estado: experimental. Revisa arquitetura Java e Go considerando regras específicas do projeto e evidências. Copie o diretório completo para um local de skills suportado pelo agente (consulte a documentação da versão instalada), ou solicite explicitamente que leia SKILL.md e revise um diff. O uso manual não exige instalação nem acesso à rede.

Exemplo: "Revise este diff usando skills/architecture-review/SKILL.md. Consulte os ADRs aplicáveis e cite os arquivos. Não altere o código."

A skill é consultiva, não impõe regras nem garante correção. Consulte [avaliações](evaluations/README.pt-BR.md) para fixtures e comparação com baseline. A eficácia real de modelos ainda não foi medida.

Na raiz do repositório, execute:
```sh
python3 skills/architecture-review/evaluations/evaluate.py --self-test
```
