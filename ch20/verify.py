"""Check published receiving cases against their business records.
Book: Chapter 20, section 20.4
Run: python lab.py check try20
"""
import sqlite3

# Each row states the inspected order, revision, message count, probe, effective units and route.
EXPECTED = {
    "baseline": ("PO-BASELINE", 1, 1, 6, 6, "open"),
    "partial": ("PO-PARTIAL", 1, 2, 6, 9, "complete"),
    "replay": ("PO-PARTIAL", 1, 3, 6, 9, "complete"),
    "reverse": ("PO-REVERSE", 1, 3, 3, 3, "open"),
    "wrong": ("PO-WRONG", 1, 1, None, None, "review"),
    "missing": ("PO-MISSING", 1, 1, None, None, "review"),
    "conflict": ("PO-CONFLICT", 1, 2, 6, None, "review"),
    "excess": ("PO-EXCESS", 1, 3, 6, 10, "review"),
    "revised": ("PO-PARTIAL", 2, 2, 6, 3, "open"),
    "blind": ("PO-K27", 4, 6, 14, 17, "complete"),
}


def verify(action, rows, folder):
    if action not in EXPECTED or not (folder / "dock.sqlite").is_file():
        return False
    key, rev, count, probe, total, route = EXPECTED[action]
    receipt = f"{key}-r{rev}" if route == "complete" else "-"
    expected = [(total, receipt)] if route == "complete" else []
    db = sqlite3.connect((folder / "dock.sqlite").as_uri()+"?mode=ro", uri=True)
    try:
        stored = db.execute("SELECT units, receipt FROM received WHERE id=? AND revision=?",
                            (key, rev)).fetchall()
    finally:
        db.close()
    return stored == expected and rows == [
        f"order {key} revision {rev} | messages {count}",
        f"first arrival units {probe} | active units {total}",
        f"route {route} | receipt {receipt} | rows for revision {len(expected)}"]
