"""Check the three recorded observations for Chapter 5.
Book: Chapter 5, section 5.3
Run: python lab.py check try05
"""
import json


def verify(code: str, rows: list[str]) -> bool:
    if code in {"P7", "P12"}:
        expected = {"quantity": {"P7": 0, "P12": 4}[code], "status": "available"}
    elif code == "P9":
        expected = {"status": "unavailable"}
    else:
        expected = {"status": "missing"}
    return rows == [f"call lookup code={code}",
                    "result lookup " + json.dumps(expected, sort_keys=True),
                    "text reader checked"]
