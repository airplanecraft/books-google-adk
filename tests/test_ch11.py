"""Check a complete revision cycle and a same-version refusal.
Book: Chapter 11, section 11.4
Run: python -m unittest discover -s tests -p test_ch11.py
"""
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import subprocess
import sys
import unittest


class ReviewTests(unittest.TestCase):
    def exercise(self, solution):
        root = Path(__file__).resolve().parents[1]
        cmd = [sys.executable, str(root / solution)]
        return subprocess.check_output(cmd, text=True)

    def test_revision(self):
        rows = self.exercise("ch11/solutions/cycle.py")
        self.assertIn("stop: forbidden", rows)
        self.assertIn("Verified P7", rows)

    def test_refusal(self):
        rows = self.exercise("ch11/solutions/hold.py")
        self.assertNotIn("handoff P7", rows)
        self.assertIn("decision=hold", rows)

    def test_foreign_call_and_tampered_report(self):
        source = Path(__file__).resolve().parents[1]
        with TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copy(source / "lab.py", root)
            shutil.copytree(source / "ch11", root / "ch11")

            def lab(*args, check=True):
                return subprocess.run(
                    [sys.executable, str(root / "lab.py"), *args],
                    text=True, capture_output=True, check=check,
                )

            for name in ["left", "right"]:
                lab("start", "11", "--work", name)
                lab("run", name, "--action", "start")
            folder = root / "work/right"
            reply = folder / "answer.json"
            shutil.copyfile(root / "work/left/answer.json", reply)
            rejected = lab("run", "right", "--action", "answer")
            self.assertIn("stop: unmatched call", rejected.stdout)
            self.assertIn("pending submitted=2", rejected.stdout)
            self.assertNotIn("handoff P7", rejected.stdout)
            report = folder / "result.txt"
            text = report.read_text().replace("stop: unmatched call", "sent")
            report.write_text(text)
            check = lab("check", "right", check=False)
            self.assertNotEqual(check.returncode, 0)
            reply.write_text((folder / "ticket.json").read_text())
            packet = folder / "current.json"
            revised = json.loads(packet.read_text())
            revised.update(form="B", invoice="B")
            packet.write_text(json.dumps(revised))
            changed = lab("run", "right", "--action", "answer")
            self.assertIn("stale submitted=2 checked=2", changed.stdout)
            self.assertNotIn("handoff P7", changed.stdout)
