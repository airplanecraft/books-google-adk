"""Grade the case revision and the resulting handoff ledger.
Book: Chapter 13, section 13.4
Run: python lab.py check try13
"""


def verify(code: str, rows: list[str]) -> bool:
    return rows == [
        f"{code} observed revision=2", "R1 reply lost",
        f"{code} current revision=3", "R1 v2 dispatch history receipt=1",
        "R1 v2 archive conflict", "R2 v2 dispatch stale",
        "R2 v3 dispatch created receipt=2", "R3 v3 dispatch created receipt=3",
        "saved 1 R1 v2 dispatch", "saved 2 R2 v3 dispatch",
        "saved 3 R3 v3 dispatch",
    ]
