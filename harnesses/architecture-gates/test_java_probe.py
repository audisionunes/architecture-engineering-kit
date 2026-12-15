import unittest
from unittest.mock import patch

from verify_java_probe import expected_failure, main


class JavaProbeTest(unittest.TestCase):
    def test_only_the_expected_failure_is_accepted(self):
        report = ("BUILD FAILURE Architecture Violation DomainService Storage "
                  "Tests run: 1, Failures: 1, Errors: 0")
        self.assertTrue(expected_failure(1, report))
        self.assertFalse(expected_failure(0, report))
        self.assertFalse(expected_failure(1, "BUILD FAILURE COMPILATION ERROR"))
        self.assertFalse(expected_failure(1, report.replace("Storage", "Other")))
        self.assertFalse(expected_failure(1, report + " COMPILATION ERROR"))

    def test_mismatched_release_never_invokes_maven(self):
        with patch.dict("os.environ", {"AEK_JAVA_RELEASE": "25", "MAVEN_ARGS": "-Dmaven.compiler.release=17"}, clear=True):
            with patch("verify_java_probe.subprocess.run") as run:
                self.assertEqual(main(), 1)
                run.assert_not_called()
