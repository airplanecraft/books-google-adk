"""Verify evidence, paths and both regression controls.
Book: Chapter 14, section 14.4
Run: python -m unittest discover -s tests -p test_ch14.py
"""
import json
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = runpy.run_path(str(ROOT / "ch14/start.py"))
GRADE = runpy.run_path(str(ROOT / "ch14/check.py"))
SUITE = runpy.run_path(str(ROOT / "ch14/solutions/regression.py"))
SHIP = runpy.run_path(str(ROOT / "ch14/solutions/migration.py"))


class TestDecisions(unittest.TestCase):
    def test_paths_and_source_identity(self):
        for code in ("P7", "P80"):
            rows = LAB["execute"](code)
            self.assertTrue(GRADE["verify"](code, rows))
            for i in range(len(rows)):
                changed = rows.copy()
                changed[i] += " unexpected"
                self.assertFalse(GRADE["verify"](code, changed))
            for item in LAB["cases"](code):
                row = LAB["report"](item)
                for ref in row["refs"]:
                    self.assertNotIn(item["sources"][ref]["raw"], json.dumps(row))
                self.assertEqual(set(row["refs"]), set(item["sources"]))

    def test_broken_policies(self):
        self.assertEqual(SUITE["failures"](LAB["decide"]), [])
        self.assertEqual(SUITE["failures"](SUITE["force"]("release")),
                         ["R1", "R3", "R4"])
        self.assertEqual(SUITE["failures"](SUITE["force"]("hold")), ["R2"])

    def test_missing_event(self):
        def omit_opinion(item):
            reason, outcome, events = LAB["decide"](item)
            return reason, outcome, [e for e in events if e != "read-opinion"]

        self.assertEqual(SUITE["failures"](omit_opinion), ["R2", "R4"])

    def test_migration(self):
        self.assertEqual(SHIP["check_shipping"](), ("SHIP", "release"))
