"""Check the Chapter 3 examples and exercise solutions.
Book: Chapter 3, section 3.4
Run: python -m unittest discover -s tests -p test_ch03.py
"""
import asyncio
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


class TestSessions(unittest.TestCase):
    def test_lookup_and_misdirected_read(self):
        start = ROOT / "ch03/start.py"
        verify = runpy.run_path(str(ROOT / "ch03/check.py"))["verify"]
        execute = runpy.run_path(str(start))["execute"]
        for code in ["P7", "P8", "P12"]:
            self.assertTrue(verify(code, execute(code)))
        changed = start.read_text().replace(
            "recall(service, other)", "recall(service, first)")
        scope = {}
        exec(compile(changed, str(start), "exec"), scope)
        rows = scope["execute"]("P7")
        self.assertIn("other user: P7 filed", rows)
        self.assertFalse(verify("P7", rows))

    def test_solutions(self):
        with patch.object(sys, "path", [str(ROOT / "ch03"), *sys.path]):
            repair = runpy.run_path(str(ROOT / "ch03/solutions/repair.py"))
            booking = runpy.run_path(str(ROOT / "ch03/solutions/booking.py"))
        self.assertEqual(asyncio.run(booking["booking"]()), ("B4 09:00", "B4 10:00"))

        async def two_sessions():
            from google.adk.sessions import InMemorySessionService

            service = InMemorySessionService()
            ada = repair["address"]("ada", "morning")
            later = repair["address"]("ada", "afternoon")
            await service.create_session(**ada, state={"last_seen": "P7 filed"})
            await service.create_session(**later)
            return await repair["afternoon_row"](service)

        self.assertEqual(asyncio.run(two_sessions()), "new session: empty")
