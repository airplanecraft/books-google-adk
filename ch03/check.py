"""Check the saved rows for the three addresses.
Book: Chapter 3, section 3.3
Run: python lab.py check try03
"""


def verify(code: str, rows: list[str]) -> bool:
    initial = "filed" if code in {"P7", "P12"} else "missing"
    return rows == [
        f"turn 1 lookup: {code} {initial}",
        f"turn 2 recall: {code} {initial}",
        "new session: empty",
        "other user: empty",
        f"source now: {code} revised",
        f"before lookup: {code} {initial}",
        f"after lookup: {code} revised",
    ]
