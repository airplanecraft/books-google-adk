"""Check two copies and a late replacement across arrival orders.
Book: Chapter 9, section 9.4
Run: python ch09/solutions/copies.py
"""
from pathlib import Path
import runpy

example = runpy.run_path(str(Path(__file__).resolve().parents[1] / "start.py"))
merge = example["merge"]
form = dict(case="P22", source="form", revision=2, raw="device=A",
            value="A", failed=False)
old = dict(form, source="invoice", revision=1)
invoice = dict(old, revision=2, raw="device=B", value="B")

for records, expected in (([form, form.copy(), old], "incomplete"),
                          ([form, old, invoice], "review")):
    for rows in (records, list(reversed(records))):
        assert merge(rows, "P22", 2) == expected
    print(expected, "in both orders")
