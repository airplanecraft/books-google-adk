"""Check the whole receipt against the independently specified case.
Book: Chapter 5, section 5.3
Run: python lab.py check try05
"""
import json


def verify(action, rows, folder) -> bool:
    expected = {
        "baseline": ("P7", {"status": "available", "quantity": 0}, 1),
        "missing": ("P8", {"status": "missing"}, 1),
        "offline": ("P9", {"status": "unavailable"}, 0),
        "wrong-type": (7, {"status": "invalid"}, 0),
        "positive": ("P12", {"status": "available", "quantity": 4}, 1),
    }
    if action not in expected:
        return False
    code, result, reads = expected[action]
    return rows == [
        f"call lookup code={code!r}",
        "result lookup " + json.dumps(result, sort_keys=True),
        "text reader checked",
        f"counts calls=1 body=1 reads={reads}",
    ]
