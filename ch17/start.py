"""Audit a fresh local filing run.
Book: Chapter 17, section 17.1
Run: python lab.py run try17
"""
import asyncio
import json
import sqlite3
from pathlib import Path
from audit import record, run, save


def execute(action: str) -> list[str]:
    if action not in {"demo", "baseline", "gap", "error", "stale", "force", "block"}:
        raise ValueError("Unknown action.")
    case = json.loads(Path("case.json").read_text())
    if action in {"stale", "force"}:
        case["approval"] = case["revision"] - 1
    case["fault"] = action
    with sqlite3.connect("register.sqlite") as db:
        db.execute("CREATE TABLE IF NOT EXISTS filed(request TEXT PRIMARY KEY, "
                   "packet TEXT, revision INTEGER, approval INTEGER, receipt TEXT)")
        db.execute("DELETE FROM filed WHERE request=?", (case["request"],))
    events = asyncio.run(run(case))
    save("private.json", events)
    view = [e for e in events if action != "gap" or e["stage"] != "checked"]
    save("view.json", view)
    rows = record(case["request"], view)
    save("public.json", rows)
    return rows
