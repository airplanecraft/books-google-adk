"""Check evidence validation, packet identity and address transfer.
Book: Chapter 6, section 6.4
Run: python -m unittest discover -s tests -p test_ch06.py
"""
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
start = runpy.run_path(str(root / "ch06/start.py"))
verify = runpy.run_path(str(root / "ch06/check.py"))["verify"]


class RecordsTest(unittest.TestCase):
    def test_check(self):
        for code in ("P7", "P8", "P9", "P10", "P07"):
            rows = start["execute"](code)
            self.assertTrue(verify(code, rows))
            self.assertFalse(verify(code, rows[:-1]))
            self.assertFalse(verify(code, rows[:2] + ["approved"] + rows[3:]))

    def test_revision_and_blank(self):
        raw = '{"device":" "}'
        row = start["candidate"]("P7", "form", "1", raw)
        with self.assertRaises(start["ValidationError"]) as caught:
            start["Evidence"].model_validate(row)
        self.assertEqual({item["loc"][0] for item in caught.exception.errors()},
                         {"value", "revision"})

    def test_solutions(self):
        for path in ("ch06/solutions/pair.py", "ch06/solutions/address.py"):
            subprocess.run([sys.executable, path], cwd=root,
                           check=True, capture_output=True)
