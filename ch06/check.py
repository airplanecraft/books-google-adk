"""Check the saved rows against the supplied document fixtures.
Book: Chapter 6, section 6.4
Run: python lab.py check try06
"""
def verify(code: str, rows: list[str]) -> bool:
    form = 'form valid value=A raw={"device":"A"}'
    changed = {
        "P8": 'invoice rejected value missing raw={}',
        "P9": 'invoice rejected value string_type raw={"device":3}',
        "P10": 'invoice rejected value string_pattern_mismatch raw={"device":""}',
    }
    invoice = changed.get(code, 'invoice valid value=B raw={"device":"B"}')
    expected = [
        (1, form), (1, invoice),
        (1, "incomplete" if code in changed else "conflict"),
        (2, form), (2, 'invoice valid value=A raw={"device":"A"}'),
        (2, "awaiting review"),
    ]
    return rows == [f"{code} r{rev} {text}" for rev, text in expected]
