"""Reconcile a snapshot and conditionally hand off its reviewed revision.
Book: Chapter 16, section 16.4
Run: python ch16/solutions/order.py
"""
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from order_demo import demonstration
from order_io import readable, report
from order_review import turn


def reconcile(target, events):
    if type(target) is not int or target < 1 or not all(map(readable, events)):
        return "fault", "?"
    arrivals = {}
    withdrawn = set()
    for e in events:
        batch = e["batch"]
        if e["kind"] == "withdraw":
            withdrawn.add(batch)
        else:
            arrivals.setdefault(batch, set()).add(e["units"])
    if withdrawn - arrivals.keys() or any(len(q) != 1 for q in arrivals.values()):
        return "review", "?"
    units = sum(next(iter(q)) for b, q in arrivals.items() if b not in withdrawn)
    if units > target:
        return "review", units
    return ("wait" if units < target else "await_signature"), units


async def process(folder, ledger, revision, target, events, answer, on_pause):
    path, units = reconcile(target, events)
    if path == "await_signature":
        path = await turn(folder, ledger.code, revision)
        on_pause()
        if answer is not None:
            vote = await turn(folder, ledger.code, revision, answer)
            path = ledger.commit(revision) if vote == "accept" else "hold"
    return report(ledger.code, revision, path, units, events, ledger.count())


def execute(code: str) -> list[str]:
    return demonstration(code, process)


if __name__ == "__main__":
    print(*execute("P7"), sep="\n")
