"""Run the independent order checker against the solution and a broken merge.
Book: Chapter 16, section 16.4
Run: python -m unittest discover -s tests -p test_ch16.py
"""
import runpy
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "ch16"))


class Orders(unittest.TestCase):
    def test_counterexample(self):
        result = subprocess.run(
            [sys.executable, str(root / "ch16/solutions/counterexample.py")],
            capture_output=True, text=True, check=True)
        self.assertIn("still needs review", result.stdout)

    def test_submission(self):
        check = runpy.run_path(str(root / "ch16/check.py"))["verify_workspace"]
        solution = (root / "ch16/solutions/order.py").read_text()
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            task = folder / "task.py"
            task.write_text(solution)
            rows = runpy.run_path(str(task))["execute"]("P27")
            self.assertTrue(check("P27", rows, folder))
            task.write_text(solution.replace("if units > target:",
                                             "if units >= target:"))
            self.assertFalse(check("P27", rows, folder))
