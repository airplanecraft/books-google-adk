"""Translate one reader action into a packet, opinion or receipt.
Book: Chapter 15, section 15.2
Run: python ch15/actions.py
"""
import asyncio
import sqlite3
from pathlib import Path

from intake import inspect_packet
from ledger import deliver, install, report
from review import opinion


def answer(book: sqlite3.Connection, folder: Path, code: str,
           submitted: int, decision: str) -> str:
    saved = asyncio.run(opinion(folder, code, submitted, "lookup"))
    if saved == "unopened":
        return saved
    current, = book.execute("SELECT revision FROM packets WHERE code=?",
                            (code,)).fetchone()
    if current != submitted:
        return "stale"
    return asyncio.run(opinion(folder, code, submitted, decision))


def perform(book: sqlite3.Connection, folder: Path, code: str,
            action: str) -> list[str]:
    imports = {"intake": 1, "correct": 2, "reopen": 3}
    if action in imports:
        revision = imports[action]
        route, rows = asyncio.run(inspect_packet(folder, code, revision))
        install(book, code, revision, route, rows)
        fields = " ".join(f"{row['source']}={row['value']}" for row in rows)
        return [f"packet {code} r{revision} {fields} route={route}"]
    if action == "audit":
        rows = report(book, code)
        packet = book.execute("SELECT revision FROM packets WHERE code=?",
                              (code,)).fetchone()
        if packet:
            saved = asyncio.run(opinion(folder, code, packet[0], "lookup"))
            rows[0] += f" opinion={saved}"
        return rows
    current = book.execute("SELECT revision,route FROM packets WHERE code=?",
                           (code,)).fetchone()
    if not current:
        return ["import a packet first"]
    revision, route = current
    if action == "late":
        submitted = revision - 1
        if submitted < 1:
            return ["no previous revision"]
        result = answer(book, folder, code, submitted, "accept")
        return [f"reply {code} r{submitted} {result}"]
    if action == "old":
        revision -= 1
    if action in ("open", "accept", "hold"):
        if route != "await_signature":
            return [f"review blocked route={route}"]
        if action == "open":
            result = asyncio.run(opinion(folder, code, revision, action))
        else:
            result = answer(book, folder, code, revision, action)
        return [f"review {code} r{revision} {result}"]
    if action in ("send", "old"):
        if revision < 1:
            return ["no previous revision"]
        decision = asyncio.run(opinion(folder, code, revision, "lookup"))
        outcome = deliver(book, code, revision, decision)
        count, = book.execute("SELECT count(*) FROM handoffs WHERE code=?",
                              (code,)).fetchone()
        return [f"send {code} r{revision} {outcome} rows={count}"]
    raise ValueError("Choose an action from the Chapter 15 README")
