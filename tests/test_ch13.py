"""Check receipt replay, concurrency, stale reads and rollback.
Book: Chapter 13, section 13.4
Run: python -m unittest discover -s tests -p test_ch13.py
"""
import runpy
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier

ROOT = Path(__file__).resolve().parents[1]
APP = runpy.run_path(str(ROOT / "ch13/start.py"))
VERIFY = runpy.run_path(str(ROOT / "ch13/check.py"))["verify"]


class TestWrites(unittest.TestCase):
    def test_copy_and_mutation(self):
        self.assertTrue(VERIFY("P07", APP["execute"]("P07")))
        wrong = runpy.run_path(str(ROOT / "ch13/solutions/wrong.py"))
        rows = wrong["execute"]("P07")
        self.assertIn("R2 v2 dispatch created receipt=2", rows)
        self.assertFalse(VERIFY("P07", rows))

    def test_solutions(self):
        for script, result in [
            ("ch13/solutions/independent.py",
             ["created receipt=1", "history receipt=1", "created receipt=2", "2"]),
            ("ch13/solutions/rollback.py",
             ["interrupted before commit", "2", "0"]),
        ]:
            out = subprocess.check_output([sys.executable, script], cwd=ROOT, text=True)
            self.assertEqual(out.splitlines(), result)

    def test_interleaving_and_constraints(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "case.db"
            with closing(sqlite3.connect(path)) as db:
                observed = APP["prepare"](db, "P7")
                with closing(sqlite3.connect(path)) as other, other:
                    other.execute("UPDATE packets SET revision=3 WHERE code='P7'")
                self.assertEqual(APP["send"](db, "P7", "X", observed, "d"), "stale")
                gate = Barrier(2)

                def submit():
                    with closing(sqlite3.connect(path)) as writer:
                        gate.wait(timeout=5)
                        return APP["send"](writer, "P7", "X", 3, "d")

                with ThreadPoolExecutor(2) as pool:
                    results = [pool.submit(submit) for _ in range(2)]
                    self.assertCountEqual([f.result(timeout=10) for f in results],
                                          ["created receipt=1", "history receipt=1"])
                with self.assertRaises(sqlite3.IntegrityError), db:
                    db.execute("INSERT INTO handoffs(code,request,revision,desk) "
                               "VALUES('P7','X',3,'d')")
                self.assertEqual(db.execute("SELECT COUNT(*) FROM handoffs").fetchone(), (1,))
