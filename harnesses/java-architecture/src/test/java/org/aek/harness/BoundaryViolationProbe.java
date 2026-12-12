package org.aek.harness;

import com.tngtech.archunit.core.importer.ClassFileImporter;
import org.junit.jupiter.api.Test;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

// Run explicitly: the expected failure demonstrates a blocking gate.
class BoundaryViolationProbe {
    @Test
    void forbiddenDependencyBlocks() {
        noClasses().that().resideInAPackage("..domain..")
                .should().dependOnClassesThat().resideInAPackage("..infrastructure..")
                .check(new ClassFileImporter().importPackages("org.aek.fixture.boundary"));
    }
}
