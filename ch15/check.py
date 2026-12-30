"""Check the current case against its published handoff and report.
Book: Chapter 15, section 15.4
Run: python ch15/check.py
"""
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def verify_workspace(code: str, rows: list[str], folder: Path) -> bool:
    if not (folder / "desk.db").is_file():
        return False
    with closing(sqlite3.connect(folder / "desk.db")) as book:
        packet = book.execute("SELECT revision,route,evidence FROM packets "
                              "WHERE code=?", (code,)).fetchone()
        handoffs = book.execute("SELECT revision,desk,request,receipt FROM "
                                "handoffs WHERE code=?", (code,)).fetchall()
    if not packet or packet[:2] != (3, "await_signature"):
        return False
    evidence = json.loads(packet[2])
    refs = [(row["case"], row["revision"], row["source"]) for row in evidence]
    if refs != [(code, 3, "form"), (code, 3, "invoice")]:
        return False
    request = f"{code}-r3"
    receipt = f"H-{request}"
    expected = [f"report {code} r3 route=await_signature refs=form@3,invoice@3 opinion=accept",
                "handoff rows=1", f"receipt {receipt} r3 desk=claims"]
    return (handoffs == [(3, "claims", request, receipt)]
            and rows[-3:] == expected)
