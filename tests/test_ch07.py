"""Exercise both ADK routes and reject a repeated consultation.
Book: Chapter 7, section 7.4
Run: python -m unittest discover -s tests -p test_ch07.py
"""
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DelegationTest(unittest.TestCase):
    def test_paths(self):
        run = runpy.run_path(str(ROOT / "ch07/start.py"))["execute"]
        verify = runpy.run_path(str(ROOT / "ch07/check.py"))["verify"]
        for code in ("P7", "P12"):
            rows = run(code)
            self.assertTrue(verify(code, rows))
            self.assertFalse(verify("P07", rows))
        bad = runpy.run_path(str(ROOT / "ch07/solutions/repeated.py"))["execute"]
        self.assertFalse(verify("P7", bad("P7")))

    def test_service(self):
        rows = subprocess.check_output([sys.executable, "ch07/solutions/service.py"],
                                       cwd=ROOT, text=True).splitlines()
        self.assertEqual(rows, ["estimate desk intake",
                                "appeal transfer_to_agent desk"])

    def test_repair(self):
        rows = subprocess.check_output([sys.executable, "ch07/solutions/repeated.py"],
                                       cwd=ROOT, text=True).splitlines()
        self.assertEqual([line.split()[1] for line in rows if line.startswith("answer ")],
                         ["intake", "intake", "intake", "desk"])
        self.assertIn("Rejected P07", rows)
        self.assertEqual(rows[-1], "Verified P07")
