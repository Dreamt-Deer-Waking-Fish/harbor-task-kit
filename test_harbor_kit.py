#!/usr/bin/env python3
"""Unit tests for harbor_kit.py (zero external dependencies)."""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harbor_kit.py")


class TestHarborTaskKit(unittest.TestCase):
    def test_init_and_lint_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            r_init = subprocess.run(
                [sys.executable, SCRIPT, "init", "demo-task", "--dir", tmp],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_init.returncode, 0, r_init.stderr)

            r_lint = subprocess.run(
                [sys.executable, SCRIPT, "lint", os.path.join(tmp, "demo-task")],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_lint.returncode, 0, r_lint.stdout)
            self.assertIn("[PASS] demo-task", r_lint.stdout)

    def test_lint_catches_crlf(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, SCRIPT, "init", "bad-task", "--dir", tmp], check=True)
            sh_path = os.path.join(tmp, "bad-task", "solution", "solve.sh")
            with open(sh_path, "wb") as f:
                f.write(b"#!/usr/bin/env bash\r\necho hi\r\n")
            r_lint = subprocess.run(
                [sys.executable, SCRIPT, "lint", os.path.join(tmp, "bad-task")],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(r_lint.returncode, 0)
            self.assertIn("CRLF detected", r_lint.stdout)


if __name__ == "__main__":
    unittest.main()
