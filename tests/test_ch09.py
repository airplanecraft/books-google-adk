"""Exercise each packet variant and detect evidence loss in the reader copy.
Book: Chapter 9, section 9.4
Run: python -m unittest discover -s tests -p test_ch09.py
"""
from pathlib import Path
import runpy
import unittest

root = Path(__file__).resolve().parents[1]


class ParallelTests(unittest.TestCase):
    def test_sources(self):
        execute = runpy.run_path(str(root / "ch09/start.py"))["execute"]
        verify = runpy.run_path(str(root / "ch09/check.py"))["verify"]
        for code in ("P7", "P8", "P9", "P10", "P11", "P007"):
            self.assertTrue(verify(code, execute(code)), code)
        wrong = runpy.run_path(str(root / "ch09/solutions/lost.py"))["execute"]
        self.assertFalse(verify("P7", wrong("P7")))

    def test_exercises(self):
        for path in ("ch09/solutions/copies.py", "ch09/solutions/dispatch.py"):
            runpy.run_path(str(root / path), run_name="__main__")
