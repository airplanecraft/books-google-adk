"""Check each saved observation against the chapter fixtures.
Book: Chapter 9, section 9.3
Run: python lab.py check try09
"""
def verify(code: str, rows: list[str]) -> bool:
    revision = 2 if code in ("P9", "P11") else 1
    form = f"form@{revision}=A"
    invoice, route = {
        "P8": ("form@1=A", "incomplete"),
        "P9": ("invoice@1=A", "incomplete"),
        "P10": ("invoice@1=fault", "fault"),
        "P11": ("invoice@2=A", "await_signature"),
    }.get(code, ("invoice@1=B", "review"))
    expected = []
    for mode in ("serial", "forward", "reverse"):
        pair = (invoice, form) if mode == "reverse" else (form, invoice)
        expected.append(f"{mode} {code} r{revision} {' '.join(pair)} route={route}")
    return rows == expected
