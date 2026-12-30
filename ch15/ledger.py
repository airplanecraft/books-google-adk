"""Compare current business state and issue a single receipt.
Book: Chapter 15, section 15.3
Run: python ch15/ledger.py
"""
import json
import sqlite3
from pathlib import Path


def connect(folder: Path) -> sqlite3.Connection:
    book = sqlite3.connect(folder / "desk.db")
    book.executescript("""
        CREATE TABLE IF NOT EXISTS packets(
            code TEXT PRIMARY KEY, revision INTEGER, route TEXT, evidence TEXT);
        CREATE TABLE IF NOT EXISTS handoffs(
            code TEXT, revision INTEGER, desk TEXT, request TEXT UNIQUE,
            receipt TEXT UNIQUE, PRIMARY KEY(code, revision));
    """)
    return book


def install(book: sqlite3.Connection, code: str, revision: int,
            route: str, rows: list) -> None:
    payload = json.dumps(rows, sort_keys=True)
    with book:
        book.execute("BEGIN IMMEDIATE")
        current = book.execute("SELECT revision,route,evidence FROM packets "
                               "WHERE code=?", (code,)).fetchone()
        if current and current == (revision, route, payload):
            return
        expected = current[0] + 1 if current else 1
        if revision != expected:
            raise ValueError(f"Import revision {expected} next")
        book.execute("INSERT OR REPLACE INTO packets VALUES (?,?,?,?)",
                     (code, revision, route, payload))


# region: commit
def deliver(book: sqlite3.Connection, code: str, revision: int,
            opinion: str, desk: str = "claims") -> str:
    request = f"{code}-r{revision}"
    with book:
        book.execute("BEGIN IMMEDIATE")
        old = book.execute("SELECT revision,desk,receipt FROM handoffs "
                           "WHERE request=?", (request,)).fetchone()
        if old:
            if old[:2] != (revision, desk):
                return "request conflict"
            return f"history {old[2]}"
        current = book.execute("SELECT revision,route FROM packets "
                               "WHERE code=?", (code,)).fetchone()
        if not current or current[0] != revision:
            return "stale"
        if current[1] != "await_signature" or opinion != "accept":
            return "hold"
        receipt = f"H-{request}"
        book.execute("INSERT INTO handoffs VALUES (?,?,?,?,?)",
                     (code, revision, desk, request, receipt))
        return f"written {receipt}"
# endregion


def report(book: sqlite3.Connection, code: str) -> list[str]:
    packet = book.execute("SELECT revision,route,evidence FROM packets "
                          "WHERE code=?", (code,)).fetchone()
    if not packet:
        return [f"report {code} absent"]
    revision, route, evidence = packet
    refs = ",".join(f"{row['source']}@{revision}" for row in json.loads(evidence))
    rows = book.execute("SELECT revision,desk,receipt FROM handoffs WHERE code=? "
                        "ORDER BY revision", (code,)).fetchall()
    result = [f"report {code} r{revision} route={route} refs={refs}",
              f"handoff rows={len(rows)}"]
    return result + [f"receipt {receipt} r{rev} desk={desk}"
                     for rev, desk, receipt in rows]
