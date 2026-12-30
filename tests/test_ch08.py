"""Test conditional dispatch and application faults on independent inputs.
Book: Chapter 8, section 8.4
Run: python -m unittest discover -s tests -p test_ch08.py
"""
import contextlib
import io
import runpy
import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
chapter = root / "ch08"


class RouteTests(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(chapter))
        self.addCleanup(sys.path.remove, str(chapter))
        self.execute = runpy.run_path(str(chapter / "start.py"))["execute"]
        self.verify = runpy.run_path(str(chapter / "check.py"))["verify"]

    def test_outcomes_and_wrong_policies(self):
        for code in ("P7", "P8", "P9", "P10", "P73"):
            with self.subTest(code=code):
                self.assertTrue(self.verify(code, self.execute(code)))
        for code, last in [("P8", "end request_signature"),
                           ("P7", "end compare_originals")]:
            rows = self.execute(code)
            rows[-1] = last
            self.assertFalse(self.verify(code, rows))

    def test_repair_and_history(self):
        history = runpy.run_path(str(root / "ch08/solutions/history.py"))
        self.assertEqual(history["history"](), [
            "P7 r1", "route review", "end compare_originals",
            "P7 r2", "route await_signature", "end request_signature"])
        with contextlib.redirect_stdout(io.StringIO()) as output:
            runpy.run_path(str(root / "ch08/solutions/source_swap.py"),
                           run_name="__main__")
        self.assertIn("returned form r2 A", output.getvalue())
        self.assertIn("fault unfinished invoice", output.getvalue())
        self.assertTrue(output.getvalue().endswith("end request_signature\n"))
        copy = runpy.run_path(str(root / "ch08/solutions/fault_copy.py"))
        self.assertEqual(copy["execute"]("P7"), [
            "case P7 target r2", "call form", "fault unfinished form"])
