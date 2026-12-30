"""Replay recovery cases and detect unsafe evidence reuse.
Book: Chapter 12, section 12.4
Run: python -m unittest discover -s tests -p test_ch12.py
"""
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = ROOT / "ch12"


class RecoveryTests(unittest.TestCase):
    def test_cases(self):
        sys.path.insert(0, str(CHAPTER))
        try:
            execute = runpy.run_path(str(CHAPTER / "start.py"))["execute"]
            verify = runpy.run_path(str(CHAPTER / "check.py"))["verify"]
            for code in ("P7", "P8", "P9", "P10", "P007"):
                rows = execute(code)
                self.assertTrue(verify(code, rows))
                self.assertFalse(verify(code, rows[:2] + rows[3:]))
        finally:
            sys.path.remove(str(CHAPTER))

    def test_solutions(self):
        for filename, wanted in [
            ("ch12/solutions/repair.py", "revision changed: read form and invoice"),
            ("ch12/solutions/manifest.py", "3 scale\n4 label scale seal"),
        ]:
            output = subprocess.check_output([sys.executable, filename],
                                             cwd=ROOT, text=True)
            self.assertEqual(output.strip(), wanted)
