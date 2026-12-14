package org.aek.title;

import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import org.junit.jupiter.api.Test;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static com.tngtech.archunit.library.dependencies.SlicesRuleDefinition.slices;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ArchitectureTest {
    @Test
    void domainDoesNotDependOnInfrastructureAndSlicesAreAcyclic() {
        JavaClasses classes = new ClassFileImporter().importPackages("org.aek.title");
        assertTrue(classes.contain("org.aek.title.domain.Title"));
        assertTrue(classes.contain("org.aek.title.infrastructure.MemoryStore"));
        noClasses().that().resideInAPackage("..domain..")
                .should().dependOnClassesThat().resideInAPackage("..infrastructure..").check(classes);
        slices().matching("org.aek.title.(*)..").should().beFreeOfCycles().check(classes);
    }
}
