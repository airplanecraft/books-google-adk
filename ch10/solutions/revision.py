"""Audit the type of a revision after a small edit.
Book: Chapter 10, section 10.4
Run: python ch10/solutions/revision.py
"""
import json
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "observations.json"
rows = [json.loads(line) for line in path.read_text().splitlines()]
row = next(r for r in rows if (r["chapter"], r["case"]) == ("06", "B"))
fields = json.loads(row["text"])
fields["revision"] = str(fields["revision"])
print(json.dumps(fields, sort_keys=True))
print("integer revision supported:", type(fields["revision"]) is int)
