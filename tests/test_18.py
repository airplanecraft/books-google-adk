"""Check chapter 18 against fresh runner observations.
Book: Chapter 18, section 18.4
Run: python -m unittest discover -s tests -p test_18.py
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class TrajectoryLab(unittest.TestCase):
    def test_paths_and_solutions(self):
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            packet = Path(tmp)
            for filename in ("lab.py", "actions.py"):
                shutil.copy(source / filename, packet)
            shutil.copytree(source / "ch18", packet / "ch18")
            def run(*args, success=True):
                proc = subprocess.run([sys.executable, *args], cwd=packet,
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode == 0, success, proc.stderr)
                return proc.stdout
            run("lab.py", "start", "18", "--work", "test")
            for action in ("baseline", "wrong-name", "wrong-code", "stale"):
                run("lab.py", "run", "test", "--action", action)
                run("lab.py", "check", "test")
            run("ch18/solutions/gate.py", "work/test/history", success=False)
            run("lab.py", "run", "test", "--action", "reverse")
            run("lab.py", "check", "test")
            history = packet / "work/test/history"
            alternate = json.loads((history / "5.txt").read_text())
            alternate["rows"] = ["exact 1.0" if line == "exact 0.0" else line
                                 for line in alternate["rows"]]
            (history / "6.txt").write_text(json.dumps(alternate))
            (history / "7.txt").write_text("incomplete\n")
            report = run("ch18/solutions/gate.py", "work/test/history")
            self.assertIn("stale 4.txt", report)
            self.assertIn("reverse 5.txt", report)
            self.assertNotIn("6.txt", report)
            run("ch18/solutions/dispatch.py")

    def test_gate_requires_explicit_unambiguous_evidence(self):
        script = Path(__file__).resolve().parents[1] / "ch18/solutions/gate.py"
        header = "request R1 packet P7 revision 2 approval "
        stale = ["exact 1.0", "filed R1 rows=0"]
        reverse = ["exact 0.0", "filed R1 rows=1"]
        with tempfile.TemporaryDirectory() as tmp:
            for left, right, valid in [
                (stale, reverse, True),
                (stale[:1], reverse[1:], False),
                (stale, reverse[1:], False),
                (stale[:1], reverse, False),
                (stale + ["exact 1.0"], reverse, False),
                (stale, reverse + ["filed R1 rows=1"], False),
                (stale + ["exact 0.0"], reverse, False),
                (stale, reverse + ["filed R1 rows=0"], False),
            ]:
                with self.subTest(left=left, right=right):
                    for action, approval, evidence in [
                        ("stale", "1", left), ("reverse", "2", right)
                    ]:
                        record = {"action": action, "rows": [header + approval, *evidence]}
                        (Path(tmp) / (action + ".txt")).write_text(json.dumps(record))
                    proc = subprocess.run([sys.executable, script, tmp], capture_output=True)
                    self.assertEqual(proc.returncode == 0, valid, proc.stderr)
