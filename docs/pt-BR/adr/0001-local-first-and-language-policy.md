# ADR-0001 — Política de execução local e idiomas

- Status — Proposto
- Data — 2026-12-12

[English](../../en/adr/0001-local-first-and-language-policy.md) · [Princípios de arquitetura](../architecture-principles.md)

## Contexto e restrições

As pessoas que contribuem devem conseguir inspecionar a arquitetura e reproduzir as verificações principais com dados sintéticos em suas máquinas. O projeto tem foco em Java e Go e oferece orientação em inglês e português brasileiro.

## Opções consideradas

- Priorizar serviços hospedados centralizaria a configuração, com requisitos contínuos de serviço, conectividade e compartilhamento de dados.
- Priorizar a execução local, com integrações opcionais, permite a reprodução local e mantém disponíveis os recursos hospedados ativados explicitamente.
- Ampliar desde o início o suporte a outros ecossistemas aumentaria a cobertura e o trabalho de testes e manutenção.

## Decisão e contrapartidas

- Permitir a execução local das análises e verificações principais após a preparação documentada, sem exigir contas em serviços hospedados ou serviços pagos. O download inicial de ferramentas e dependências pode exigir rede. Documentar as verificações que dependem de rede e fornecer um fluxo principal offline com dados sintéticos.
- Exigir ativação explícita de integrações hospedadas. Documentar o destino, as credenciais exigidas e os dados enviados antes da ativação. Manter código proprietário, dados privados e credenciais fora das fixtures do repositório. O CI hospedado pode repetir verificações locais e adicionar verificações específicas do GitHub quando documentadas.
- Adotar Java e Go como ecossistemas-alvo das verificações e aplicações de referência mantidas pelo projeto. Scripts de apoio podem usar outras linguagens já disponíveis no conjunto de ferramentas documentado. A expansão do suporte oficial exige uma decisão separada e evidências de capacidade de manutenção.
- Manter o inglês como versão canônica e atualizar as versões voltadas ao usuário em PT-BR no mesmo PR quando houver mudanças na política ou nos fluxos de trabalho.

## Consequências e riscos

Quem contribui precisa de ferramentas e instruções de configuração documentadas. Execuções offline têm cobertura menor para verificações que dependem de metadados hospedados. Manter dois ecossistemas e dois idiomas de documentação requer exemplos, testes e revisão em paralelo.

## Verificação e critérios de conformidade

Para cada nova funcionalidade principal, documente as versões das ferramentas, a preparação e um comando local. Após instalar as dependências, execute o comando com acesso de saída à rede desabilitado, sem credenciais de serviços hospedados e com uma fixture sintética. Para verificações baseadas em regras, exercite um caso conforme e um caso não conforme. Registre as saídas esperadas e a cobertura exclusiva do ambiente hospedado. Revise ambas as versões para conferir comandos, requisitos e limitações. O repositório atualmente fornece orientações de política. Execute essas verificações à medida que as implementações forem incorporadas.

## Condição para revisão

Reavalie quando houver evidências de que uma capacidade principal não pode ser executada localmente, de que um ecossistema adotado não pode ser mantido ou de que a equipe pode assumir os testes e a manutenção de outro ecossistema.
