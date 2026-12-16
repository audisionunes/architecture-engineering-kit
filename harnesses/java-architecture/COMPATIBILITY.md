# Java source and bytecode compatibility

[Português (Brasil)](COMPATIBILITY.pt-BR.md)

Modes: Assess, Govern. The synthetic Maven and ArchUnit checks retain Java 17
as their default. The Foundation CI matrix uses runner-provisioned JDKs and
compiles the same fixtures separately with `--release` 17, 21 and 25. It
checks actual classfile headers, including the classes imported by ArchUnit:

| JDK and compiler release | Required classfile major | Scope |
| --- | --- | --- |
| 17 | 61 | Existing baseline |
| 21 | 65 | Intermediate LTS |
| 25 | 69 | Java 25 compatibility |

CI records the actual JDK, Maven, POM versions and release. Each matrix entry
runs the architecture harness, expected boundary and cycle violations, the
separate blocking probe, fitness evidence, reference functional and legacy
architecture tests, plus design and modernization demonstrations with their
intentional functional and architecture regressions. Synthetic tests require
the expected diagnostics; compilation/tool failures do not count as detected
violations. The baseline and improved modernization tests remain unchanged.
For generated scaffold and modernization copies, the classfile check runs
before the temporary files are removed. No real target code is executed.

## Run in an approved environment

Provision an approved matching JDK, Maven 3.9+, and reviewed dependencies in
an isolated environment. From the repository root, for example with JDK 25:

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

Use matching `17` or `21` values and JDKs for the other matrix entries. The
`MAVEN_ARGS` variable supplies the release to every nested Maven invocation;
`AEK_JAVA_RELEASE` enables classfile checks in the temporary demonstrations.
The Java demonstration, probe and fitness scripts reject a missing, duplicate
or mismatched pair before running Maven. Set the compiler release exactly once
in `MAVEN_ARGS`, not JVM option variables. With neither setting, ordinary Maven
execution keeps the POM's Java 17 default. Explicit compatibility runs also
check probe and fitness classfile headers after clean compilation.
Maven writes build outputs and may download dependencies from the configured
repository; after approved provisioning add `-o` to `MAVEN_ARGS` for offline
execution. Never run an untrusted target build without authorization and
approved host isolation. Maven's default release remains 17 outside this
explicit compatibility run.

## Dependency and supply-chain evidence

The three existing POMs retain ArchUnit **1.4.1**, JUnit Jupiter **5.10.3**,
Maven clean **3.4.0**, resources **3.3.1**, compiler **3.13.0**, and Surefire
**3.5.2**; no dependency was upgraded. The
[ArchUnit 1.4.1 release notes](https://github.com/TNG/ArchUnit/releases/tag/v1.4.1)
explicitly state Java 25/classfile 69 support. The
[Maven compiler 3.13.0 documentation](https://maven.apache.org/plugins-archives/maven-compiler-plugin-3.13.0/examples/set-compiler-release.html)
documents `--release`, and the
[Java 25 VM specification](https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-4.html#jvms-4.1)
defines classfile versions. The [JUnit 5.10.3 guide](https://docs.junit.org/5.10.3/user-guide/)
states the runtime baseline, but does not specifically attest Java 25; the
same applies to treating Surefire 3.5.2 as a Java 25 guarantee. Their actual
combination is tested here rather than inferred from a vendor claim. Direct
versions remain pinned; transitive artifact hashes and runner JDK/Maven patch
versions are not locked or independently attested. CI uses the existing
full-SHA-pinned checkout action and no new action. Review artifacts, trusted
repository access, provenance and organization policy before adoption.

## Lexical scope and evaluation integrity

The fixture compiles records, sealed types, `instanceof` patterns and text
blocks at 17+, and record/switch patterns at 21+. For these examples the
existing analyzer reports explicit imports and masks text-block examples; it
does not resolve types or semantics. On 25 the fixture also compiles stable
module-import and compact-source examples. The analyzer rejects both with
exit 2 and no graph: module imports are unsupported and compact files lack a
package declaration. Other implicit, static, wildcard, reflective and dynamic
dependencies remain unresolved or unavailable; no graph is proof of complete
architecture or compliance. Preview features are outside this validation.

The #26 evaluation source and acceptance files and their frozen hashes are
unchanged. CI revalidates their manifests; no truth labels or reviewer
solutions are refreshed. These synthetic checks do not establish model
effectiveness, production behavior, or host-platform compatibility.
