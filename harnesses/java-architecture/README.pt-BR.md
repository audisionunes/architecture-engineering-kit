# Harness de arquitetura Java

[English](README.md)

Modos: Govern, Assess. Este projeto sintético usa Java 17 por padrão e demonstra verificações ArchUnit específicas do projeto. Veja a [matriz de compatibilidade Java 17/21/25](COMPATIBILITY.pt-BR.md). Ele complementa testes, CI ou harnesses de agentes existentes. A plataforma anfitriã continua responsável por especificações, orquestração, permissões e segurança. A compatibilidade com uma plataforma específica depende de seus pontos de extensão e ainda não foi validada.

## Execução

Use JDK 17 e Maven 3.9 em ambiente isolado aprovado. A primeira execução exige acesso aprovado ao Maven Central e baixa dependências e plugins Maven. Revise versões fixadas e dependências transitivas antes do uso. O exemplo não inclui Maven wrapper nem atualização silenciosa. Após disponibilizar as dependências no repositório local Maven, repita offline.

```sh
mvn -B clean test
mvn -o -B clean test
```

Execute os comandos no diretório deste exemplo. O Maven grava resultados em `target/` e dependências em seu repositório local configurado. O primeiro comando exige rede se o cache estiver vazio. Ambos devem terminar com sucesso. O XML Surefire e o código de saída podem ser consumidos pelo CI existente. Uma saída diferente de zero indica falha da verificação, inclusive por compilação ou infraestrutura. Examine os diagnósticos antes de classificá-la como violação arquitetural.

## O que é verificado

- A fixture válida contém pacotes de domínio e infraestrutura. O domínio não depende da infraestrutura; a infraestrutura pode depender do domínio.
- A fixture negativa de fronteira faz uma classe de domínio depender da infraestrutura. O teste verifica que o ArchUnit relata a violação com os nomes esperados.
- A fixture negativa de ciclo contém dois pacotes que dependem um do outro. O teste verifica que o ArchUnit relata as classes esperadas no ciclo.

Todas as fixtures são compiladas antes dos testes JUnit. As duas fixtures negativas devem violar suas regras, portanto seus testes só passam quando as violações esperadas são relatadas. Falhas de compilação ou ferramentas reprovam o build e não contam como detecção de violação. Uma suíte vazia reprova. O escopo se limita aos pacotes explícitos das fixtures. São exemplos de restrições do projeto, sem impor uma arquitetura universal.

## Adaptação e limites

Em um projeto autorizado, defina escopo, pacotes, exclusões e dependências próprios e execute seu build aprovado no CI ou fluxo de agentes existente. Não execute builds de repositórios não confiáveis automaticamente. O [critério de segurança corporativa](../../docs/pt-BR/enterprise-adoption-security.md) exige isolamento e controles aprovados pela organização.

O ArchUnit inspeciona bytecode Java compilado. Depende das classes e dependências disponíveis na importação e não comprova comportamento em execução, reflexão, configuração, outros repositórios ou regras de negócio. O [Analisador de Dependências](../../plugins/dependency-analyzer/README.pt-BR.md) relata imports léxicos do código e [Architecture Metrics](../../plugins/architecture-metrics/README.pt-BR.md) relata contagens parciais observadas de pacotes. Os escopos e resultados são distintos.

O capítulo 6, “Governance and Fitness Functions”, de Richards e Ford, *Fundamentals of Software Architecture*, segunda edição, fundamenta o uso de verificações automatizadas. As regras e testes são exemplos do AEK. Este projeto não implementa o mecanismo de políticas, o controle de qualidade de CI ou a composição de fitness das issues #15, #16 e #39.

## Dependências

ArchUnit 1.4.1 é publicado pela TNG Technology Consulting sob Apache-2.0. JUnit Jupiter 5.10.3 é publicado pelo projeto JUnit sob EPL-2.0. Os plugins Maven são publicados pelo projeto Apache Maven. O POM fixa essas versões diretas e as versões dos plugins Maven clean, resources, compiler e Surefire. Maven Central fornece os artefatos e dependências transitivas. O POM não fixa todos os hashes transitivos nem comprova proveniência dos artefatos. Revise a árvore de dependências e a política de repositórios antes do uso.

Referências: [guia ArchUnit](https://www.archunit.org/userguide/html/000_Index.html), [releases ArchUnit](https://github.com/TNG/ArchUnit/releases).
