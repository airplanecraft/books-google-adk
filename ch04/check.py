"""Grade the instruction experiment, Chapter 4, section 4.4.
Book: Chapter 4, section 4.4
Run: python lab.py check try04
"""


def verify(code: str, rows: list[str]) -> bool:
    return rows == [
        "instruction Desk: repeat the packet number.",
        f"message user {code}",
        "event intake received",
    ]
