# Architecture Engineering Kit

[English](README.md)

Kit open source de engenharia arquitetural AI-Native para Java e Go.

O AEK é a base de engenharia de uma estratégia mais ampla de engenharia agentiva orientada a produto. Apoio à liderança é uma iniciativa futura separada do MVP do AEK. Consulte o [registro estratégico](https://github.com/audisionunes/architecture-engineering-kit/issues/52).

**Integração e pré-requisitos:** O AEK complementa plataformas existentes de desenvolvimento agêntico; não substitui o desenvolvimento orientado por especificações (SDD), agentes de código, orquestração ou harnesses de execução de LLMs. Quem adota o AEK fornece seu próprio fluxo de especificações, ambiente de execução, permissões, isolamento e controles de segurança aprovados. O AEK fornece conhecimento especializado de engenharia, ferramentas de diagnóstico e verificações de adequação arquitetural do projeto, distintas dos harnesses de execução dos agentes. A avaliação local pode ser usada independentemente quando apropriado; a integração agêntica depende dos pontos de extensão disponíveis, permissões e validação. O AEK não exige alteração do fluxo de SDD existente nem afirma compatibilidade com todas as plataformas. Consulte o [registro estratégico (#52)](https://github.com/audisionunes/architecture-engineering-kit/issues/52) e o [critério de segurança para adoção (#53)](https://github.com/audisionunes/architecture-engineering-kit/issues/53).

**Estado:** pré-alpha. As funcionalidades abaixo estão planejadas, ainda não entregues.

**Aviso para uso corporativo:** O AEK é um toolkit de código aberto em pré-alfa, não um produto de segurança certificado nem uma fronteira de isolamento de agentes. Antes de utilizá-lo com repositórios ou informações corporativas, obtenha autorização da organização e revise a versão exata, os componentes executáveis, o ambiente de agentes, o modelo/provedor e os fluxos de dados. Utilize controles aprovados pela organização para isolamento, acesso à rede, autenticação, autorização e proteção de dados. Local-first não significa offline. Não exponha código proprietário, credenciais ou dados a serviços não autorizados. Se faltarem controles ou evidências exigidas, não prossiga. Não há garantia implícita de segurança ou conformidade. Consulte o [critério de segurança para adoção corporativa](docs/pt-BR/enterprise-adoption-security.md).

| Camada | Finalidade |
|---|---|
| Skills | Raciocínio arquitetural baseado em evidências |
| Plugins | Ferramentas de inspeção de dependências, decisões e topologia |
| [Harnesses](harnesses/architecture-gates/README.pt-BR.md) | Validações determinísticas e avaliações reproduzíveis de agentes |

Explore as [aplicações sintéticas de referência](reference-applications/README.pt-BR.md), a [avaliação de prontidão para agentes](skills/agentic-readiness/README.pt-BR.md) e a [priorização de melhorias](skills/architecture-improvement-roi/README.pt-BR.md).

Planeje novos sistemas com o [fluxo de design de arquitetura](skills/architecture-design-workflow/README.pt-BR.md) e avalie sistemas existentes com o [fluxo de modernização](skills/architecture-modernization-workflow/README.pt-BR.md).

Use o [harness de avaliação de skills](harnesses/skill-evaluation/README.pt-BR.md) para comparações avaliadas por revisores; verificações sintéticas não comprovam eficácia de modelos.

Consulte o [roadmap](docs/pt-BR/roadmap.md), o [guia de contribuição](docs/pt-BR/contributing.md) e a [política de segurança](docs/pt-BR/security.md). Veja os [princípios de arquitetura para Java e Go](docs/pt-BR/architecture-principles.md).

Inglês é o idioma canônico; documentação voltada ao usuário deve ter versão em PT-BR. Execução local, sem serviços pagos obrigatórios. Não aceitamos código ou dados proprietários.

Licença Apache-2.0. Inspirado em princípios de engenharia arquitetural, incluindo os discutidos em *Fundamentals of Software Architecture*, de Mark Richards e Neal Ford; projeto independente, não oficial.

## Modos de operação

- **Design** desenvolve a arquitetura a partir de requisitos e restrições de negócio.
- **Assess** diagnostica sistemas existentes com evidências e métricas determinísticas.
- **Transform** planeja e executa mudanças incrementais aprovadas, preservando comportamento, contratos e integridade dos dados.
- **Govern** verifica continuamente decisões por meio de funções de adequação e controles de CI.

Cada capacidade declara seus modos. A escolha de estilo considera finalidade de negócio, evidências e contrapartidas. Alterações em aplicações alvo exigem autorização explícita.
