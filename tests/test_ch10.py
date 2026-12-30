"""Exercise the two-request desk and its deliberate failure.
Book: Chapter 10, section 10.4
Run: python -m unittest discover -s tests -p test_ch10.py
"""
import asyncio
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestReview(unittest.TestCase):
    def test_baseline(self):
        sys.path.insert(0, str(ROOT / "ch10"))
        try:
            task = runpy.run_path(str(ROOT / "ch10/start.py"))
            check = runpy.run_path(str(ROOT / "ch10/check.py"))["verify"]
            for case in ("P7", "P8", "P07"):
                rows = task["execute"](case)
                self.assertTrue(check(case, rows))
                self.assertFalse(check(case, rows[:-1]))
            refusal = runpy.run_path(str(ROOT / "ch10/solutions/refusal.py"))
            rows = refusal["execute"]("P7")
            self.assertIn("P7 state hold", rows)
            self.assertFalse(check("P7", rows))
        finally:
            sys.path.pop(0)

    def test_old_revision_and_repeat(self):
        sys.path.insert(0, str(ROOT / "ch10"))
        try:
            from review import Desk

            async def exercise():
                desk = Desk()
                try:
                    await desk.open("P7", 3, "A", "A")
                    status = await desk.reply("P7", "P7", "P7-r2", "accept")
                    self.assertEqual(status, "wrong call")
                    self.assertEqual(await desk.status("P7"), "pending")
                    call = await desk.call("P7")
                    self.assertEqual(await desk.reply("P7", "P7", call.id, "hold"), "hold")
                    before = await desk.store.get_session(**desk.address("P7"))
                    count = len(before.events)
                    again = await desk.reply("P7", "P7", call.id, "accept")
                    self.assertEqual(again, "already answered")
                    after = await desk.store.get_session(**desk.address("P7"))
                    self.assertEqual((len(after.events), after.state["status"]), (count, "hold"))
                finally:
                    await desk.runner.close()

            asyncio.run(exercise())
        finally:
            sys.path.pop(0)

    def test_pairing(self):
        path = ROOT / "ch10/solutions/pairs.py"
        rows = subprocess.check_output([sys.executable, path], text=True)
        self.assertEqual(rows.splitlines(), ["P31 delivery: wrong case",
                                            "P41 delivery: ready", "P31 state pending"])
