# ADR-0002: Modos de operação do ciclo de arquitetura

- Status: Proposto
- Data: 2026-12-12

## Contexto e restrições

Usuários de Java e Go precisam de design, avaliação, modernização e governança alinhados ao negócio. Preservar execução local, documentação bilíngue e aprovação explícita antes de alterar aplicações alvo.

## Opções consideradas

Restringir o escopo à avaliação limita decisões de implementação e modernização. Modos de ciclo de vida oferecem pontos de entrada explícitos, com capacidades utilizáveis de forma independente.

## Decisão e contrapartidas

Adotar Design, Assess, Transform e Govern. Cada capacidade declara seus modos. Escolher estilos conforme requisitos, restrições, evidências e contrapartidas. Isso aumenta a manutenção de documentação e avaliações.

## Consequências e riscos

Projetos novos e existentes exigem evidências e verificações distintas. Capacidades existentes precisam declarar seu escopo. Estilos exigem justificativa contextual.

## Verificação e critérios de conformidade

Revisar declarações e documentação bilíngue. Avaliar fluxos futuros com cenários sintéticos Java e Go, preservando comportamento e medições de referência nas transformações. Registrar evidências indisponíveis sem inventar resultados.

## Condição para revisão

Reavaliar quando evidências de usuários indicarem lacunas no ciclo ou inviabilidade de manter um modo.
