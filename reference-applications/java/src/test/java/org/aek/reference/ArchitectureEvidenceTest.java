package org.aek.reference;

import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.lang.EvaluationResult;
import org.junit.jupiter.api.Test;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static com.tngtech.archunit.library.dependencies.SlicesRuleDefinition.slices;
import static org.junit.jupiter.api.Assertions.*;

class ArchitectureEvidenceTest {
    @Test
    void knownLegacyBoundaryAndCycleAreObserved() {
        JavaClasses classes = new ClassFileImporter().importPackages("org.aek.reference");
        assertTrue(classes.contain("org.aek.reference.domain.QuoteService"));
        assertTrue(classes.contain("org.aek.reference.infrastructure.ReceiptFormatter"));
        assertTrue(classes.contain("org.aek.reference.infrastructure.MemoryStore"));
        EvaluationResult boundary = noClasses().that().resideInAPackage("..domain..")
                .should().dependOnClassesThat().resideInAPackage("..infrastructure..").evaluate(classes);
        assertTrue(boundary.hasViolation());
        assertTrue(boundary.getFailureReport().toString().contains("ReceiptFormatter"));
        EvaluationResult cycle = slices().matching("org.aek.reference.(*)..")
                .should().beFreeOfCycles().evaluate(classes);
        assertTrue(cycle.hasViolation());
        assertTrue(cycle.getFailureReport().toString().contains("domain"));
        assertTrue(cycle.getFailureReport().toString().contains("infrastructure"));
    }
}
