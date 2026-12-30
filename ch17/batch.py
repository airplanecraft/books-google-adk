"""Compare four filing decisions in separate temporary workspaces.
Book: Chapter 17, section 17.3
Run: python ch17/batch.py
"""
import sqlite3
import tempfile
from contextlib import chdir
from pathlib import Path
from start import execute

fixture = Path(__file__).with_name("case.json").read_bytes()
for action, should_file in [("baseline", True), ("stale", False),
                            ("force", False), ("block", True)]:
    with tempfile.TemporaryDirectory() as directory, chdir(directory):
        Path("case.json").write_bytes(fixture)
        execute(action)
        with sqlite3.connect("register.sqlite") as db:
            row = db.execute("SELECT receipt FROM filed WHERE request=?", ("R1",)).fetchone()
        expected = ("F-R1",) if should_file else None
        print(action, "PASS" if row == expected else "FAIL",
              "expected", expected, "observed", row)
