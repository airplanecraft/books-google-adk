"""Find a changed argument behind a plausible stock answer.
Book: Chapter 10, section 10.4
Run: python ch10/solutions/argument.py
"""
import json
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "observations.json"
rows = [json.loads(line) for line in path.read_text().splitlines()]
row = next(r for r in rows if (r["chapter"], r["case"]) == ("05", "P8"))
row["calls"][0][1]["code"] = "P7"
name, args = row["calls"][0]
print(f'case={row["case"]} called={name} code={args["code"]} final={row["text"]}')
print("requested record supported:", args == {"code": row["case"]})
