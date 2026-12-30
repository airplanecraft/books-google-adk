"""Exercise the reader's two interfaces with fresh orders and real storage.
Book: Chapter 16, section 16.4
Run: python lab.py check try16
"""
import asyncio
import runpy
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from order_io import Ledger, slip
from order_review import SqliteSessionService


def expect(actual, wanted, label):
    if actual != wanted:
        raise ValueError(label)


def scenarios(target):
    a, b = slip("s1", "X", target - 2), slip("s2", "Y", 2)
    cut = slip("s3", "Y")
    yield [a, cut], "review", "?"
    yield [a, cut, b], "wait", target - 2
    yield [b, a, cut, slip("s4", "Y")], "wait", target - 2
    yield [a, b, slip("s4", "Y", 2)], "await_signature", target
    yield [a, b, slip("s4", "Y", 3), cut], "review", "?"
    yield [a, b, slip("s4", "Z", 1)], "review", target + 1
    yield [a, cut, dict(b, raw="")], "fault", "?"
    yield [dict(a, units=True)], "fault", "?"
    yield [], "wait", 0


async def inspect_work(mod, code):
    target = 11 + int(code[-1])
    compare = mod["reconcile"]
    for events, route, units in scenarios(target):
        for ordering in (events, events[::-1]):
            expect(compare(target, ordering), (route, units), f"merge {route}")
    events = [slip("s4", "M", target)]
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        ledger = Ledger(folder, code, 1)
        try:
            async def run(rev, items, answer, pause, path, units, count):
                calls = []
                def observe():
                    calls.append(True)
                    pause()
                row = await mod["process"](folder, ledger, rev, target, items,
                                           answer, observe)
                refs = ",".join(sorted({e["ref"] for e in items}))
                expected = (f"{code} r{rev} {path} units={units} "
                            f"refs={refs} rows={count}")
                expect(row, expected, f"report {path}")
                expect(ledger.count(), count, f"business row count {path}")
                reviews = path in {"stale", "hold", "filed", "pending"}
                expect(len(calls), int(reviews), f"review boundary {path}")
                if reviews:
                    store = SqliteSessionService(db_path=str(folder / "sessions.db"))
                    try:
                        session = await store.get_session(
                            app_name="orders", user_id="clerk",
                            session_id=f"{code}-r{rev}")
                        vote = session.state.get("vote") if session else "absent"
                        expect(vote, answer, f"saved review {path}")
                    finally:
                        await store.close()
            for items, route, qty in scenarios(target):
                if route != "await_signature":
                    await run(1, items, "accept", lambda: None, route, qty, 0)
            await run(1, events, "accept", ledger.amend, "stale", target, 0)
            await run(2, events, "reject", lambda: None, "hold", target, 0)
            ledger.amend()
            await run(3, events, None, lambda: None, "pending", target, 0)
            ledger.amend()
            revised = [slip("s8", "K", 3), slip("s9", "L", target - 3)]
            await run(4, revised, "accept", lambda: None, "filed", target, 1)
            expect(ledger.db.execute("SELECT * FROM handoffs").fetchall(),
                   [(code, 4)], "filed revision")
        finally:
            ledger.db.close()


def verify_workspace(code, rows, folder):
    try:
        mod = runpy.run_path(str(folder / "task.py"))
        expect(rows, [f"{code} r1 wait units=6 refs=s1,s2,s3 rows=0",
                      f"{code} r2 stale units=10 refs=s5,s6 rows=0",
                      f"{code} r3 filed units=10 refs=s5,s6,s7 rows=1"],
               "sample withdrawal")
        asyncio.run(inspect_work(mod, code))
    except (ValueError, KeyError, TypeError, sqlite3.Error, AssertionError) as error:
        print("First mismatch:", error)
        return False
    return True
