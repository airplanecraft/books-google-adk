"""Compare a saved baseline with the case requested by the reader.
Book: Chapter 10, section 10.4
Run: python lab.py check try10
"""


def verify(code: str, rows: list[str]) -> bool:
    other = "P7" if code == "P8" else "P8"
    return rows == [
        f"{code} r1 conflict",
        f"{code} r2 pending adk_request_input {code}-r2",
        f"{other} r2 pending adk_request_input {other}-r2",
        "case check: wrong case", "ID check: wrong call",
        f"{code} reply accept: ready", f"{code} state ready",
        f"{other} state pending", f"{code} replay: already answered",
    ]
