# Princípios de arquitetura para Java e Go

[English](../en/architecture-principles.md) · [Política de execução local e idiomas](adr/0001-local-first-and-language-policy.md)

Estes padrões orientam os componentes e exemplos de referência do kit. Ao revisar um sistema externo, identifique primeiro suas restrições e use os princípios como perguntas de revisão. Registre as evidências e o grau de confiança de cada achado.

| Princípio | Java | Go |
| --- | --- | --- |
| Direcione as dependências para o domínio | Coloque as regras de negócio em pacotes testáveis sem iniciar um framework. Mantenha os adaptadores HTTP, de persistência e de framework nas fronteiras. | Mantenha os pacotes centrais livres de imports de transporte e armazenamento. Use `internal/` para código privado do repositório e conecte as dependências no ponto de entrada. |
| Comece com a fronteira mais simples que atenda à equipe | Use pacotes dentro de um módulo para as fronteiras comuns. Introduza módulos de build quando houver necessidade de compilação independente, responsabilidade distinta ou isolamento de dependências. | Organize pacotes por responsabilidade e comece com um módulo por unidade versionada de forma independente. Defina interfaces pequenas no consumidor quando ele precisar de substituição. |
| Explicite falhas e responsabilidades por recursos | Defina prazos para chamadas remotas. Traduza falhas de infraestrutura nas fronteiras dos adaptadores e explicite quem controla a transação. | Passe `context.Context` às operações canceláveis, acrescente contexto aos erros e defina como encerrar cada goroutine. |
| Permita a verificação local do comportamento | Forneça testes determinísticos executáveis pelo wrapper Maven ou Gradle do projeto. Use dados sintéticos nas fixtures. | Execute `go test ./...` por módulo com fixtures sintéticas. Para código concorrente, execute `go test -race ./...` em uma plataforma compatível. |
| Mantenha integrações opcionais | Coloque provedores hospedados atrás de adaptadores. Forneça uma implementação local ou fixture para o fluxo principal. | Isole clientes externos em fronteiras de pacote e forneça a configuração na inicialização. Teste o comportamento principal com substitutos locais. |

### Exceções

- Um exemplo Java pequeno pode combinar a configuração do framework com a lógica da aplicação quando camadas extras dificultarem a compreensão. Mantenha as regras testáveis de forma isolada e extraia uma fronteira conforme o exemplo crescer.
- Uma migração de legado pode manter temporariamente uma dependência do núcleo para a infraestrutura. Identifique os pacotes afetados, contenha a dependência atrás de um adaptador durante a migração e defina quando removê-la.
- Um componente Go pode adicionar um módulo para uma integração com releases independentes ou usar cgo para um recurso indisponível em Go puro. Documente o impacto no build e nas plataformas suportadas e indique como verificar o fluxo principal localmente.
- Uma fronteira distribuída pode se justificar por necessidades de escala mensuradas, uma fronteira de segurança ou implantação independente. Registre o requisito e como a equipe testará timeouts, falhas parciais e compatibilidade.

Registre cada exceção em um ADR ou em uma decisão vinculada. Inclua escopo, evidências, alternativas, responsável, mitigação e uma data ou condição para revisão.

### Verificação

Na raiz de cada componente, execute os testes documentados. Use `./mvnw test` ou `./gradlew test` para Java e `go test ./...` para Go. Inspecione a direção das dependências pelos imports e pela configuração de build. Depois, execute um fluxo representativo com dados sintéticos e sem credenciais de serviços hospedados. Inclua o preparo das dependências e os pré-requisitos de rede nos passos de reprodução.

Aplique essas verificações à medida que os componentes Java e Go forem introduzidos. O sucesso dos testes unitários, por si só, é insuficiente para confirmar a direção das dependências ou a cobertura da execução local.

## Decisões e contrapartidas arquiteturais

As três leis dos autores nos capítulos 1 e 27 orientam esta prática. Toda escolha tem contrapartidas, portanto investigue custos ausentes e reavalie decisões quando as condições mudarem. Registre por que a decisão atende ao contexto de negócio e examine o conjunto de alternativas viáveis, incluindo opções intermediárias. Separe fatos, premissas e incógnitas. Estilos arquiteturais exigem justificativa contextual.

Consulte a [base de conhecimento](../knowledge/pt-BR/chapter-coverage.md).
