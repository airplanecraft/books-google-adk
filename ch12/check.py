"""Check the source attempts, revision boundary and final route.
Book: Chapter 12, section 12.4
Run: python lab.py check try12
"""


def verify(code: str, rows: list[str]) -> bool:
    expected = [f"case {code}", "r1 form attempt=1 A",
                "r1 invoice attempt=1 timeout", "probe cancelled"]
    if code == "P8":
        expected.extend(["r2 reuse=none", "r2 form attempt=1 A",
                         "r2 invoice attempt=1 A", "r2 route=await_signature"])
    else:
        value, route = {"P9": ("missing", "incomplete"),
                        "P10": ("timeout", "fault")}.get(code, ("B", "review"))
        expected.extend(["r1 reuse=form", f"r1 invoice attempt=2 {value}",
                         f"r1 route={route}"])
    return rows == expected
