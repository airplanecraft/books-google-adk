"""Compare two requests for one case at a single revision.
Book: Chapter 13, section 13.4
Run: python ch13/solutions/independent.py
"""
import runpy
import sqlite3
from contextlib import closing
from pathlib import Path

casebook = runpy.run_path(str(Path(__file__).resolve().parents[1] / "start.py"))
with closing(sqlite3.connect(":memory:")) as db:
    revision = casebook["prepare"](db, "P8")
    for request in ("D1", "D1", "D2"):
        print(casebook["send"](db, "P8", request, revision, "repairs"))
    print(db.execute("SELECT COUNT(*) FROM handoffs").fetchone()[0])
