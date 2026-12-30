"""Exercise separate interpreters, altered sources, refusal and receipt replay.
Book: Chapter 15, section 15.4
Run: python -m unittest discover -s tests -p test_ch15.py
"""
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

root = Path(__file__).resolve().parents[1]


class ClaimsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.package = Path(self.temp.name)
        shutil.copytree(root / "ch15", self.package / "ch15")
        shutil.copy(root / "lab.py", self.package)
        self.lab("start", "15", "--work", "try15")
        self.folder = self.package / "work/try15"

    def lab(self, *args, ok=True):
        result = subprocess.run([sys.executable, "lab.py", *args], cwd=self.package,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr + result.stdout)
        return result.stdout

    def action(self, name):
        return self.lab("run", "try15", "--code", "P028", "--action", name)

    def test_reopen_and_audit(self):
        for name in ("intake", "correct", "open"):
            self.action(name)
        self.assertIn("hold rows=0", self.action("send"))
        self.assertIn("pending", self.action("open"))
        self.action("reopen")
        self.assertIn("stale", self.action("late"))
        self.assertIn("stale rows=0", self.action("old"))
        for name in ("open", "accept"):
            self.action(name)
        self.assertIn("written H-P028-r3", self.action("send"))
        self.assertIn("history H-P028-r3", self.action("send"))
        self.action("audit")
        self.assertIn("Verified P028", self.lab("check", "try15"))
        with closing(sqlite3.connect(self.folder / "desk.db")) as db:
            db.execute("DELETE FROM handoffs")
            db.commit()
        self.lab("check", "try15", ok=False)

    def test_demo_and_fault(self):
        self.assertIn("send P7 r2 stale rows=0", self.lab("demo", "try15"))
        self.assertFalse((self.folder / "desk.db").exists())
        fixture = self.folder / "input.json"
        data = json.loads(fixture.read_text())
        data["1"] = {"form": []}
        fixture.write_text(json.dumps(data))
        self.assertIn("route=fault", self.action("intake"))
        self.assertIn("blocked", self.action("open"))
        self.assertIn("rows=0", self.action("send"))

    def test_missing_wiring_and_reordered_input(self):
        task = self.folder / "task.py"
        task.write_text(task.read_text().replace("MY_CASE = ()",
                                                 'MY_CASE = ("intake", "audit")'))
        self.assertIn("handoff rows=0", self.action("mine"))
        self.lab("check", "try15", ok=False)
        fixture = self.folder / "input.json"
        data = json.loads(fixture.read_text())
        data["1"] = dict(reversed(list(data["1"].items())))
        fixture.write_text(json.dumps(data))
        self.assertIn("form=A invoice=B route=review", self.action("intake"))

    def test_solutions(self):
        for path, snippet in [("ch15/solutions/hold.py", "hold rows=0"),
                              ("ch15/solutions/newcase.py", "history H-P82-r3")]:
            result = subprocess.check_output([sys.executable, path], cwd=self.package,
                                             text=True)
            self.assertIn(snippet, result)
