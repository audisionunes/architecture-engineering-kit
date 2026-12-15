# Compatibilidade de código e bytecode Java

[English](COMPATIBILITY.md)

Modos: Assess, Govern. Os testes sintéticos Maven e ArchUnit mantêm Java 17
como padrão. A matriz da Foundation CI usa JDKs provisionados pelo runner e
compila as mesmas fixtures separadamente com `--release` 17, 21 e 25. Ela
confere os cabeçalhos reais dos arquivos de classe, inclusive os importados
pelo ArchUnit:

| JDK e release de compilação | Versão major exigida | Escopo |
| --- | --- | --- |
| 17 | 61 | Baseline existente |
| 21 | 65 | LTS intermediário |
| 25 | 69 | Compatibilidade Java 25 |

A CI registra versões reais do JDK, Maven e POMs e o release. Em cada versão,
executa o harness, violações esperadas de fronteira e ciclo, o probe bloqueante,
evidência de fitness, testes funcionais e arquiteturais legados de referência,
e demonstrações de design e modernização com regressões funcionais e
arquiteturais deliberadas. Os diagnósticos esperados são obrigatórios; falhas
de compilação ou ferramenta não contam como detecção. Os testes originais de
modernização permanecem inalterados. Nas cópias temporárias de scaffold e
modernização, o bytecode é conferido antes da exclusão. Nenhuma aplicação
alvo real é executada.

## Execução em ambiente aprovado

Provisione o JDK correspondente aprovado, Maven 3.9+ e dependências revisadas
em ambiente isolado. A partir da raiz do repositório, por exemplo com JDK 25:

```sh
export AEK_JAVA_RELEASE=25
export MAVEN_ARGS='-Dmaven.compiler.release=25'
java -version
mvn -version
python3 harnesses/java-architecture/verify_language_compatibility.py --release "$AEK_JAVA_RELEASE"
mvn -B -ntp -f harnesses/java-architecture/pom.xml clean test
python3 harnesses/java-architecture/verify_classfiles.py --release "$AEK_JAVA_RELEASE" --root harnesses/java-architecture/target/test-classes org/aek/harness/ArchitectureRulesTest.class org/aek/fixture/good/domain/Order.class
python3 harnesses/architecture-gates/verify_java_probe.py
python3 harnesses/architecture-fitness/verify_java_integration.py
mvn -B -ntp -f reference-applications/java/pom.xml clean test
python3 skills/architecture-design-workflow/evaluations/verify_scaffolds.py --language java
python3 skills/architecture-modernization-workflow/evaluations/reviewer/verify_synthetic.py --language java --approve-synthetic
```

Para os demais casos, use `17` ou `21` com o JDK correspondente. `MAVEN_ARGS`
fornece o release às chamadas Maven aninhadas; `AEK_JAVA_RELEASE` habilita a
verificação de bytecode nas demonstrações temporárias. As demonstrações, o probe
e a integração de fitness rejeitam o par ausente, duplicado ou divergente antes
de executar o Maven. Defina o release exatamente uma vez em `MAVEN_ARGS`, sem
usar variáveis de opções da JVM. Sem nenhuma das duas configurações, a execução
normal mantém Java 17 como padrão do POM. Nas execuções explícitas, os
cabeçalhos do probe e de fitness também são verificados após compilação limpa.
Maven grava resultados
e pode baixar dependências do repositório configurado; após provisionamento
aprovado, acrescente `-o` a `MAVEN_ARGS` para execução offline. Não execute
builds de alvos não confiáveis sem autorização e isolamento aprovado. Fora da
execução explícita de compatibilidade, o release padrão continua 17.

## Dependências e cadeia de suprimentos

Os três POMs existentes mantêm ArchUnit **1.4.1**, JUnit Jupiter **5.10.3**,
Maven clean **3.4.0**, resources **3.3.1**, compiler **3.13.0** e Surefire
**3.5.2**; nenhuma dependência foi atualizada. As
[notas do ArchUnit 1.4.1](https://github.com/TNG/ArchUnit/releases/tag/v1.4.1)
declaram suporte a Java 25/versão de classe 69. A
[documentação do compiler 3.13.0](https://maven.apache.org/plugins-archives/maven-compiler-plugin-3.13.0/examples/set-compiler-release.html)
documenta `--release`, e a [especificação da VM Java 25](https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-4.html#jvms-4.1)
define as versões. O [guia JUnit 5.10.3](https://docs.junit.org/5.10.3/user-guide/)
define a versão mínima do runtime, mas não atesta especificamente Java 25;
tampouco presumimos garantia de Java 25 para Surefire 3.5.2. Testamos a
combinação real, sem inferir uma garantia do fornecedor. Versões diretas estão
fixadas; hashes transitivos e versões de correção do JDK/Maven do runner não
estão fixados nem atestados independentemente. A CI usa a action de checkout já
fixada por SHA completo, sem nova action. Revise artefatos, repositório,
proveniência e políticas da organização antes da adoção.

## Escopo léxico e integridade da avaliação

As fixtures compilam records, tipos sealed, padrões `instanceof` e text blocks
em 17+, e padrões de record/switch em 21+. Nesses exemplos, o analisador
existente relata imports explícitos e mascara exemplos dentro de text blocks;
ele não resolve tipos ou semântica. Em 25 também compila exemplos estáveis de
importação de módulo e arquivo compacto. O analisador rejeita ambos com saída 2
e sem grafo: imports de módulo não são suportados e arquivos compactos não
têm declaração de pacote. Dependências implícitas, estáticas, com curinga,
reflexivas e dinâmicas continuam não resolvidas ou indisponíveis; o grafo não
prova arquitetura completa nem conformidade. Recursos preview estão fora da
validação.

Fontes, testes de aceitação e hashes congelados da avaliação #26 permanecem
inalterados. A CI revalida os manifestos; não atualiza rótulos nem soluções do
revisor. Esses testes sintéticos não comprovam eficácia de modelos,
comportamento de produção ou compatibilidade com plataformas hospedeiras.
