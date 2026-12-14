import os
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from verify_classfiles import check_classes, check_if_requested


class ClassfileTest(unittest.TestCase):
    def test_expected_release_and_failure_modes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / "Test.class"
            path.write_bytes(struct.pack(">IHH", 0xCAFEBABE, 0, 69))
            stdout = StringIO()
            with redirect_stdout(stdout):
                check_classes(root, 25, ["Test.class"])
            self.assertEqual(stdout.getvalue(), "")
            with self.assertRaisesRegex(ValueError, "wrong classfile version"):
                check_classes(root, 17, ["Test.class"])
            path.write_bytes(struct.pack(">IHH", 0xCAFEBABE, 65535, 69))
            with self.assertRaisesRegex(ValueError, "wrong classfile version"):
                check_classes(root, 25, ["Test.class"])
            path.write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError, "short classfile"):
                check_classes(root, 25, ["Test.class"])
            with self.assertRaises(FileNotFoundError):
                check_classes(root, 25, ["missing.class"])

    def test_optional_check_and_unsupported_release(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with patch.dict(os.environ, {}, clear=True):
                check_if_requested(root, ["missing.class"])
            with patch.dict(os.environ, {"AEK_JAVA_RELEASE": "26"}):
                with self.assertRaisesRegex(ValueError, "unsupported release"):
                    check_if_requested(root, ["missing.class"])


if __name__ == "__main__":
    unittest.main()
