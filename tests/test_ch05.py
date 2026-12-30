"""Exercise successful results, a deliberately bare exception, and the solutions.
Book: Chapter 5, section 5.4
Run: python -m unittest discover -s tests -p test_ch05.py
"""
import runpy
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ToolResults(unittest.TestCase):
    def test_outcomes(self):
        task = runpy.run_path(str(ROOT / "ch05/start.py"))
        verify = runpy.run_path(str(ROOT / "ch05/check.py"))["verify"]
        for code in ("P7", "P12", "P9", "P07"):
            rows = task["execute"](code)
            self.assertTrue(verify(code, rows))
            self.assertFalse(verify(code, [rows[0], rows[-1]]))
        self.assertFalse(verify("P7", task["execute"]("P12")))

    def test_bare_failure(self):
        source = (ROOT / "ch05/start.py").read_text()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "task.py"
            path.write_text(source.replace("func=lookup", "func=stock"))
            task = runpy.run_path(str(path))
            with self.assertRaises(task["SourceDown"]) as caught:
                task["execute"]("P9")
            self.assertEqual(caught.exception.__notes__,
                             ["Observed events: call stock code=P9"])

    def test_solutions(self):
        runpy.run_path(str(ROOT / "ch05/solutions/retry.py"), run_name="__main__")
        lookup = runpy.run_path(str(ROOT / "ch05/solutions/balance.py"))["lookup"]
        self.assertEqual(lookup("C1"), {"status": "available", "cents": 0})
        self.assertEqual(lookup("C2"), {"status": "missing"})
        self.assertEqual(lookup("C3"), {"status": "unavailable"})
