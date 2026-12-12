# Architecture Engineering Kit

[English](README.md)

Kit open source de engenharia arquitetural AI-Native para Java e Go.

**Estado:** pré-alpha. As funcionalidades abaixo estão planejadas, ainda não entregues.

| Camada | Finalidade |
|---|---|
| Skills | Raciocínio arquitetural baseado em evidências |
| Plugins | Ferramentas de inspeção de dependências, decisões e topologia |
| Harnesses | Validações determinísticas e avaliações reproduzíveis de agentes |

Consulte o [roadmap](docs/pt-BR/roadmap.md), o [guia de contribuição](docs/pt-BR/contributing.md) e a [política de segurança](docs/pt-BR/security.md). Veja os [princípios de arquitetura para Java e Go](docs/pt-BR/architecture-principles.md).

Inglês é o idioma canônico; documentação voltada ao usuário deve ter versão em PT-BR. Execução local, sem serviços pagos obrigatórios. Não aceitamos código ou dados proprietários.

Licença Apache-2.0. Inspirado em princípios de engenharia arquitetural, incluindo os discutidos em *Fundamentals of Software Architecture*, de Mark Richards e Neal Ford; projeto independente, não oficial.

## Modos de operação

- **Design** desenvolve a arquitetura a partir de requisitos e restrições de negócio.
- **Assess** diagnostica sistemas existentes com evidências e métricas determinísticas.
- **Transform** planeja e executa mudanças incrementais aprovadas, preservando comportamento, contratos e integridade dos dados.
- **Govern** verifica continuamente decisões por meio de funções de adequação e controles de CI.

Cada capacidade declara seus modos. A escolha de estilo considera finalidade de negócio, evidências e contrapartidas. Alterações em aplicações alvo exigem autorização explícita.
