package org.aek.harness;

import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.lang.ArchRule;
import com.tngtech.archunit.lang.EvaluationResult;
import org.junit.jupiter.api.Test;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static com.tngtech.archunit.library.dependencies.SlicesRuleDefinition.slices;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ArchitectureRulesTest {
    private static final ArchRule DOMAIN_RULE = noClasses()
            .that().resideInAPackage("..domain..")
            .should().dependOnClassesThat().resideInAPackage("..infrastructure..");

    @Test
    void compliantDomainAndCycleRulesPass() {
        JavaClasses classes = new ClassFileImporter().importPackages("org.aek.fixture.good");
        assertFalse(DOMAIN_RULE.evaluate(classes).hasViolation());
        assertFalse(slices().matching("org.aek.fixture.good.(*)..").should()
                .beFreeOfCycles().evaluate(classes).hasViolation());
    }

    @Test
    void forbiddenDomainDependencyIsReported() {
        JavaClasses classes = new ClassFileImporter().importPackages("org.aek.fixture.boundary");
        EvaluationResult result = DOMAIN_RULE.evaluate(classes);
        assertTrue(result.hasViolation(), "expected a domain-to-infrastructure dependency");
        String report = result.getFailureReport().toString();
        assertTrue(report.contains("DomainService") && report.contains("Storage"),
                () -> "expected DomainService -> Storage evidence: " + report);
    }

    @Test
    void cyclicSlicesAreReported() {
        JavaClasses classes = new ClassFileImporter().importPackages("org.aek.fixture.cycle");
        EvaluationResult result = slices().matching("org.aek.fixture.cycle.(*)..").should()
                .beFreeOfCycles().evaluate(classes);
        assertTrue(result.hasViolation(), "expected cycle between alpha and beta");
        String report = result.getFailureReport().toString();
        assertTrue(report.contains("Alpha") && report.contains("Beta"),
                () -> "expected Alpha and Beta cycle evidence: " + report);
    }
}
