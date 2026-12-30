"""Observe the two tables after an interrupted transaction.
Book: Chapter 13, section 13.3
Run: python ch13/solutions/rollback.py
"""
import runpy
import sqlite3
from contextlib import closing
from pathlib import Path

casebook = runpy.run_path(str(Path(__file__).resolve().parents[1] / "start.py"))
with closing(sqlite3.connect(":memory:")) as db:
    casebook["prepare"](db, "P8")
    try:
        with db:
            db.execute("UPDATE packets SET revision=3 WHERE code=?", ("P8",))
            db.execute("INSERT INTO handoffs(code, request, revision, desk) "
                       "VALUES (?, ?, ?, ?)", ("P8", "D1", 3, "repairs"))
            raise RuntimeError("interrupted before commit")
    except RuntimeError as error:
        print(error)
    print(db.execute("SELECT revision FROM packets").fetchone()[0])
    print(db.execute("SELECT COUNT(*) FROM handoffs").fetchone()[0])
