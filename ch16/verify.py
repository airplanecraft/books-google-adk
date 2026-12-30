"""Verify the observed replies and both durable tables.
Book: Chapter 16, section 16.4
Run: python lab.py check try16
"""
import sqlite3
from contextlib import closing


def verify(action, rows, folder):
    cases = {
        "baseline": (2, 1, ["A reply dropped", "B retry approval 2 recovered F-R1"]),
        "conflict": (2, 1, ["A reply dropped", "B retry approval 1 conflict"]),
        "write-first": (3, 1, ["A reply dropped", "B committed revision 3",
                               "B retry approval 2 recovered F-R1"]),
        "revision-first": (3, 0, ["B committed revision 3", "A reply stale"]),
        "busy-release": (2, 1, ["B holds writer lock", "A first busy", "B rolled back",
                                "A retry created F-R1"]),
        "busy-commit": (3, 0, ["B holds writer lock", "A first busy",
                               "B committed revision 3", "A retry stale"]),
    }
    if action not in cases:
        return False
    rev, count, middle = cases[action]
    path = folder / "filing.sqlite"
    if not path.is_file():
        return False
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            authority = db.execute("SELECT * FROM authority").fetchall()
            filings = db.execute("SELECT request,packet,revision,approval,receipt FROM filed").fetchall()
    except sqlite3.Error:
        return False
    return (authority == [("P7", rev)]
            and filings == [("R1", "P7", 2, 2, "F-R1")] * count
            and rows == ["request R1 packet P7 revision 2 approval 2", *middle,
                         f"filed R1 rows={count}"])
