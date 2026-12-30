"""Inspect a historical Gemini export on disk.
Book: Chapter 10, section 10.1
Run: python lab.py run try10
"""
import hashlib
import json
from pathlib import Path

from compare_stock import current_stock

SOURCE = Path("observations.json")
ORIGINAL = "7af91e6d9091529e19f4bc04c76b9ff01ee6e6af96f999d595cb931489be7410"
EDITION = {"04": "04", "05": "05", "06": "07", "07": "09"}


# region: lines
def read_rows(path):
    rows = []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        try:
            rows.append(json.loads(line))
        except ValueError as error:
            raise ValueError(f"Invalid JSON on line {number}") from error
    return rows
# endregion


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


# region: reply
def response(row):
    if not row["replies"]:
        return "no response row"
    return compact(row["replies"][0])
# endregion


def detail(row):
    case = row["case"]
    if row["chapter"] == "04":
        return f'{case} | {row["author"]} | {row["text"]}'
    if row["chapter"] == "06":
        fields = json.loads(row["text"])
        return f'{case} | {compact(fields)} | revision type={type(fields["revision"]).__name__}'
    name, args = row["calls"][0]
    return f'{case} | {name} {compact(args)} | {response(row)} | {row["author"]}'


def audit_notes(row):
    chapter = row["chapter"]
    case = row["case"]
    wanted = 1 if chapter in ("05", "07") else 0
    notes = []
    if len(row["calls"]) != wanted or len(row["replies"]) != wanted:
        notes.append(f"{case} | expected {wanted} call and response entries")
    if chapter == "05":
        labels = {"P7": "available 0", "P8": "missing", "P9": "unavailable"}
        if row["text"] != labels.get(case):
            notes.append(f"{case} | final stock text differs")
    if chapter == "06" and row["author"] != "intake":
        notes.append(f"{case} | unexpected final author")
    if chapter == "07" and row["text"] != "conflict":
        notes.append(f"{case} | final route text differs")
    return notes


def execute(action: str) -> list[str]:
    rows = read_rows(SOURCE)
    if action == "demo":
        same = hashlib.sha256(SOURCE.read_bytes()).hexdigest() == ORIGINAL
        result = [f"first-edition export | original bytes={same} | cases={len(rows)}"]
        for old, new in EDITION.items():
            cases = [r["case"] for r in rows if r["chapter"] == old]
            result.append(f"old {old} -> current {new} | " + ", ".join(cases))
        return result
    if action == "baseline":
        result = []
        for row in rows:
            notes = audit_notes(row)
            if notes:
                result.extend(notes)
            else:
                result.append(row["chapter"] + " | " + detail(row))
        return result
    if action == "compare":
        result = []
        for row in rows:
            if row["chapter"] == "05":
                call, reply, text = current_stock(row["case"])
                result.extend([f'archive {detail(row)}',
                               f'local {row["case"]} | {call} | {reply} | {text}'])
        return result
    routes = [r for r in rows if r["chapter"] == "07"]
    if action == "blind":
        return ["final words only | " + r["text"] for r in routes]
    if action in ("routes", "cut"):
        if action == "cut":
            next(r for r in routes if r["case"] == "transfer")["replies"].clear()
        return [detail(r) + " | " + r["text"] for r in routes]
    raise ValueError("Choose baseline, compare, blind, routes or cut.")
