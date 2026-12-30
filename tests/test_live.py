"""Check the opt-in boundary and the evidence required for live decisions.
Book: Chapter 7, section 7.4
Run: python -m unittest discover -s tests -p test_live.py
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from live.gateway import Budget, LIMIT, charge
from live.run import check

class LiveTests(unittest.TestCase):
    def test_preview(self):
        p = subprocess.run([sys.executable, "-m", "live.run"], text=True, capture_output=True)
        self.assertEqual(p.returncode, 0)
        self.assertIn("No requests", p.stdout)

    def test_budget(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ledger.db"
            for _ in range(LIMIT):
                Budget(path).reserve("test")
            with self.assertRaises(RuntimeError):
                Budget(path).reserve("test")
        self.assertEqual(charge(1000, 100), 800)

    def test_wrong_tool(self):
        self.assertFalse(check("05", "P8", [("lookup", {"code":"P7"})],
                               [{"status":"missing"}], "intake", "missing"))

    def test_false_zero(self):
        self.assertFalse(check("05", "P8", [("lookup", {"code":"P8"})],
                               [{"status":"missing"}], "intake", "available 0"))

    def test_wrong_route(self):
        self.assertFalse(check("07", "transfer", [("desk", {})], [],
                               "intake", "conflict"))

    def test_wrong_field(self):
        self.assertFalse(check("06", "A", [], [], "intake",
                               '{"case":"P7","revision":2,"value":"B"}'))

    def test_schema_size(self):
        from google.genai import types
        from live.tasks import Reading
        from live.gateway import config_size
        cfg = types.GenerateContentConfig(response_schema=Reading)
        self.assertGreater(config_size(cfg), config_size(types.GenerateContentConfig()))

    def test_unexpected_field(self):
        self.assertFalse(check("06", "A", [], [], "intake",
                               '{"case":"P7","revision":2,"value":"A","extra":"B"}'))

    def test_recorded_routes(self):
        self.assertTrue(check("07", "transfer", [("transfer_to_agent", {"agent_name":"desk"})],
                              [{"result":None}], "desk", "conflict"))
        self.assertFalse(check("07", "transfer", [("transfer_to_agent", {"agent_name":"desk"})],
                               [{"result":None}], "intake", "conflict"))

    def test_recorded_evidence(self):
        import json
        from live.tasks import CASES
        path = Path(__file__).resolve().parents[1] / "live/observations.txt"
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        self.assertEqual([(r["chapter"], r["case"]) for r in rows],
                         [(ch, case) for ch, cases in CASES.items() for case in cases])
        for row in rows:
            row["calls"] = [tuple(c) for c in row["calls"]]
            row.pop("passed")
            self.assertTrue(check(**row))

    def test_missing_key(self):
        from live.gateway import gateway
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            with self.assertRaises(ValueError):
                gateway("test", path / ".env", path / "usage.db")
            self.assertFalse((path / "usage.db").exists())

    def test_paid_switch_is_exact(self):
        for switch in ["--l", "--li", "--liv"]:
            with tempfile.TemporaryDirectory() as folder:
                p = subprocess.run([sys.executable, "-m", "live.run", switch,
                                    "--env-file", str(Path(folder)/"missing.env")],
                                   text=True, capture_output=True)
                self.assertEqual(p.returncode, 2)
                self.assertIn("unrecognized arguments", p.stderr)
