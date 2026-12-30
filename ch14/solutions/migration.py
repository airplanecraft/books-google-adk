"""Check report minimization after a shipping-field change.
Book: Chapter 14, section 14.4
Run: python ch14/solutions/migration.py
"""
import json
import runpy
from pathlib import Path

lab = runpy.run_path(str(Path(__file__).resolve().parents[1] / "start.py"))


def check_shipping():
    item = lab["packet"]("P8", "SHIP", 2, "accept", 2)
    marker = "Dock 7 extension 4321"
    for source in item["sources"].values():
        source["delivery_contact"] = marker
    row = lab["report"](item)
    assert marker not in json.dumps(row)
    assert set(row) == {"case", "request", "revision", "refs", "reason",
                        "outcome", "events"}
    assert all(item["sources"][ref]["delivery_contact"] == marker
               for ref in row["refs"])
    return row["request"], row["outcome"]


if __name__ == "__main__":
    print(*check_shipping())
