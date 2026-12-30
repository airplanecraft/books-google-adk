"""Check the saved calls, returns and destination against the fixtures.
Book: Chapter 8, section 8.3
Run: python lab.py check try08
"""


def verify(code: str, rows: list[str]) -> bool:
    form, invoice, route, end = {
        "P7": ("r2 A", "r2 A", "await_signature", "request_signature"),
        "P8": ("r1 A", "r1 B", "review", "compare_originals"),
        "P9": ("r1 A", "r2 A", "incomplete", "request_copy"),
        "P10": ("absent", None, None, None),
    }.get(code, ("absent", "absent", "incomplete", "request_copy"))
    target = 1 if code == "P8" else 2
    expected = [f"case {code} target r{target}", "call form",
                f"returned form {form}", "call invoice"]
    if invoice is None:
        expected.append("fault unfinished invoice")
    else:
        expected.extend([f"returned invoice {invoice}", f"route {route}",
                         f"end {end}"])
    return rows == expected
