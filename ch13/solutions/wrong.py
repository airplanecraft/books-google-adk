"""Demonstrate a missing revision comparison.
Book: Chapter 13, section 13.1
Run: python ch13/solutions/wrong.py
"""
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


def prepare(db, case):
    db.executescript("""
        CREATE TABLE packets (
            code TEXT PRIMARY KEY, revision INTEGER NOT NULL);
        CREATE TABLE handoffs (
            receipt INTEGER PRIMARY KEY, code TEXT NOT NULL,
            request TEXT NOT NULL, revision INTEGER NOT NULL,
            desk TEXT NOT NULL, UNIQUE(code, request));
    """)
    # region: seed
    with db:
        db.execute("INSERT INTO packets VALUES (?, ?)", (case, 2))
    row = db.execute(
        "SELECT revision FROM packets WHERE code = ?", (case,)
    ).fetchone()
    return row[0]
    # endregion


def send(db, case, request, revision, desk):
    with db:
        # region: lookup
        db.execute("BEGIN IMMEDIATE")
        old = db.execute(
            "SELECT receipt, revision, desk FROM handoffs "
            "WHERE code = ? AND request = ?", (case, request)
        ).fetchone()
        if old:
            number, saved_revision, saved_desk = old
            if (revision, desk) == (saved_revision, saved_desk):
                return f"history receipt={number}"
            return "conflict"
        # endregion
        # region: insert
        change = db.execute(
            "INSERT INTO handoffs(code, request, revision, desk) "
            "SELECT code, ?, revision, ? FROM packets "
            "WHERE code = ? AND ? > 0",
            (request, desk, case, revision),
        )
        if change.rowcount == 0:
            return "stale"
        return f"created receipt={change.lastrowid}"
        # endregion


def execute(code: str) -> list[str]:
    with TemporaryDirectory() as folder:
        path = Path(folder) / "desk.db"
        with closing(sqlite3.connect(path)) as db:
            seen = prepare(db, code)
            rows = [f"{code} observed revision={seen}"]
            # region: loss
            try:
                send(db, code, "R1", seen, "dispatch")
                raise TimeoutError("reply lost")
            except TimeoutError as error:
                rows.append(f"R1 {error}")
            # endregion
            with closing(sqlite3.connect(path)) as clerk, clerk:
                clerk.execute(
                    "UPDATE packets SET revision = revision + 1 "
                    "WHERE code = ?", (code,)
                )
            current, = db.execute(
                "SELECT revision FROM packets WHERE code = ?", (code,)
            ).fetchone()
            rows.append(f"{code} current revision={current}")
            attempts = [
                ("R1", seen, "dispatch"), ("R1", seen, "archive"),
                ("R2", seen, "dispatch"), ("R2", current, "dispatch"),
                ("R3", current, "dispatch"),
            ]
            for request, revision, desk in attempts:
                status = send(db, code, request, revision, desk)
                rows.append(f"{request} v{revision} {desk} {status}")
            records = db.execute(
                "SELECT receipt, request, revision, desk FROM handoffs "
                "WHERE code = ? ORDER BY receipt", (code,)
            )
            for number, request, revision, desk in records:
                rows.append(f"saved {number} {request} v{revision} {desk}")
            return rows


if __name__ == "__main__":
    print(*execute("P7"), sep="\n")
