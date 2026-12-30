"""Check an access receipt against known fixture outcomes.
Book: Chapter 6, section 6.4
Run: python lab.py check try06
"""
import json


def verify(action, rows, folder):
    cases = {
        "demo": ("P8", "P7", "denied", (1, 0, 0)),
        "blocked": ("P8", "P7", "denied", (1, 0, 0)),
        "baseline": ("P7", "P7", "available", (1, 1, 1)),
        "missing": ("P8", "P8", "missing", (1, 1, 1)),
        "direct-block": ("P8", "P7", "denied", (0, 0, 0)),
        "direct-allow": ("P7", "P7", "available", (0, 0, 1)),
        "other-block": ("P7", "P12", "denied", (1, 0, 0)),
        "other-allow": ("P12", "P12", "available", (1, 1, 1)),
    }
    if action not in cases:
        return False
    selected, requested, status, (calls, body, reads) = cases[action]
    result = {"status": status}
    if status == "available":
        result["quantity"] = {"P7": 0, "P12": 4}[requested]
    expected = [f"selected={selected} requested={requested}"]
    if calls:
        expected.append(f"call lookup code={requested!r}")
    prefix = "result lookup " if calls else "direct stock "
    expected.append(prefix + json.dumps(result, sort_keys=True))
    expected.append(f"counts calls={calls} body={body} reads={reads}")
    return rows == expected
