# Critério de segurança para adoção corporativa

[English](../en/enterprise-adoption-security.md)

**Estado: bloqueado.** Este documento descreve requisitos e evidências para revisão independente. Atualmente o AEK fornece instruções para skills e scripts locais de avaliação, sem um ambiente de execução de agentes que imponha os controles abaixo. Não inicie piloto corporativo até a organização verificar os controles no agente, plataforma e provedor efetivos e aprovar explicitamente o piloto. Execução local não garante operação offline nem impede que provedores e integrações recebam código.

## Responsabilidade e integração

Para planejamento, considere disponível uma plataforma de segurança aprovada pela organização. Essa premissa não comprova uma implantação específica. Integre os controles aprovados de isolamento, segurança de rede, autenticação, autorização e proteção de dados. O AEK não precisa substituir essas plataformas. Registre versões, pré-requisitos de integração, restrições configuradas, verificação independente e lacunas do piloto efetivo.

O AEK continua responsável pela integridade e revisão de suas skills, scripts, dependências e distribuição, pelos padrões seguros e pelas avaliações sintéticas pertinentes. A organização continua responsável pela aprovação e pelos controles que opera. Mantenha a issue #53 aberta até que as evidências e os critérios aplicáveis sejam atendidos.

## Escopo e modelo de ameaças

Trate repositório alvo, pull requests, arquivos, texto de skills, saída de modelos e ferramentas e artefatos de terceiros como dados não confiáveis. Revise as ameaças para cada implantação.

| Ameaça | Exemplo de exposição | Controle ou evidência necessária |
| --- | --- | --- |
| Prompts e skills maliciosos | Conteúdo do repositório induz o agente a ignorar políticas. | Isole dados não confiáveis, restrinja ferramentas independentemente dos prompts, revise skills e teste injeção. |
| Execução ou escrita não autorizada | Um agente altera arquivos, inicia processos ou envia uma branch. | Montagens somente leitura por padrão, execução de processos negada sem escopo explícito, escrita temporária apenas no caminho aprovado e proibição de push, merge e deploy autônomos. |
| Exfiltração ou roubo de credenciais | Uma ferramenta lê um token herdado ou envia código a um endpoint. | Remova segredos herdados e credenciais amplas, limite leituras e negue saída de rede por padrão. Permita apenas endpoints aprovados e teste DNS, proxy e conexões diretas. |
| Travessia de caminhos e escape por link simbólico | Um caminho aprovado é resolvido fora da raiz permitida. | Imponha acesso no sistema operacional e teste caminhos resolvidos, links simbólicos e condições de corrida no ambiente implantado. |
| Comprometimento de dependências, CI ou atualizações | Dependência ou action alterada executa código controlado por atacante. | Revise identificadores imutáveis, verifique hashes ou assinaturas, examine vulnerabilidades e proveniência e impeça atualizações silenciosas. |
| Escalação de privilégios | Um processo escapa do isolamento ou acessa serviços do host. | Use isolamento verificado independentemente, privilégios mínimos, criação restrita de processos e ausência de sockets privilegiados. |

Uma instrução em prompt não constitui fronteira de segurança. Se a plataforma não puder impor e demonstrar as restrições aplicáveis, bloqueie a execução. Registre testes adversariais sintéticos de injeção, escrita proibida, acesso a segredos, travessia, escape por link simbólico e saída de rede. Inclua controles positivos para demonstrar que os testes detectam falhas. Registre plataforma, versão, comandos, resultados esperados e observados e riscos residuais sem dados sensíveis. O repositório ainda não fornece essa evidência de ponta a ponta para um ambiente de agentes.

## Revisão do fluxo de dados

Para **cada agente e provedor de modelo efetivos**, documente versão, conta, endpoint, prompts e código enviados, logs, telemetria, caches, retenção, local de armazenamento, acesso e exclusão. Inventarie servidores MCP e plugins, processos, credenciais, destinos e permissões. Documente proxies, DNS, CI, canais de atualização e relatórios de falha. Confirme destinos e retenção na documentação do provedor e na configuração da organização. Destinos ou retenção desconhecidos bloqueiam a aprovação. Não envie código ou dados proprietários a serviços não aprovados. Use evidências sintéticas ou anonimizadas localmente.

O repositório não determina um único ambiente ou provedor e este documento não comprova o fluxo de dados de nenhum deles. Mesmo um endpoint aprovado pode receber contexto sensível, portanto a classificação dos dados também importa.

## Evidências da cadeia de suprimentos e release

Revise cada script, hook, skill, instalador, dependência e workflow de CI na revisão candidata. Registre origem, versão, identidade imutável, licença, proveniência e resultado da revisão. Verifique artefatos por hashes ou assinaturas confiáveis e revise o material de release. Gere e avalie uma SBOM para cada artefato executável distribuído e verifique vulnerabilidades conhecidas. Documente instalação reproduzível, verificação, atualização, revogação e rollback. Evite curl-to-shell e atualizações silenciosas. A distribuição está planejada em [#28](https://github.com/audisionunes/architecture-engineering-kit/issues/28).

Na versão examinada, a [automação de segurança](repository-security.md) especifica Actions fixadas e downloads de scanners verificados por SHA-256. Dependency Review, Gitleaks e zizmor offline cobrem riscos específicos de CI. Sua presença não comprova isolamento de agentes nem cobre todos os artefatos e dependências. Verifique a execução e configuração atuais separadamente. As configurações do repositório são acompanhadas em [#3](https://github.com/audisionunes/architecture-engineering-kit/issues/3).

## Decisão do piloto e resposta a incidentes

Antes da aprovação, revise independentemente o commit candidato, o inventário de agentes e provedores, controles efetivamente impostos, fluxos de dados, resultados adversariais sintéticos, evidências da cadeia, riscos residuais e plano de rollback. Identifique uma pessoa responsável e registre a aprovação de segurança da organização. Evidência ausente ou reprovada bloqueia o piloto.

Em caso de suspeita de comprometimento, interrompa o agente e os jobs relevantes, revogue tokens e integrações afetados, contenha a saída de rede, preserve evidências adequadamente anonimizadas, rotacione credenciais expostas e retorne a uma versão verificada. Siga a [política de reporte privado](security.md). Reavalie os critérios quando mudarem ambiente, provedor, permissões, endpoints, dependências ou release.
