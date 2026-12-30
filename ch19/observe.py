"""Extract the minimum evidence for a claims handoff.
Book: Chapter 19, section 19.4
Run: python ch19/observe.py work/try19
"""
import argparse
import asyncio
import json
from pathlib import Path
import sqlite3

from google.adk.sessions.sqlite_session_service import SqliteSessionService


async def observe(folder):
    case = json.loads((folder / "current.json").read_text())
    request, revision = case["request_id"], case["revision"]
    index = json.loads((folder / "index.json").read_text())
    path = folder / "sessions.sqlite"
    if not path.is_file():
        raise ValueError("No session database in this workspace")
    service = SqliteSessionService(db_path=str(path))
    try:
        session = await service.get_session(app_name="claims", user_id="desk",
                          session_id=f"{request}-r{revision}")
        calls = [] if session is None else [
            c for event in session.events for c in event.get_function_calls()]
        replies = [] if session is None else [
            r for event in session.events for r in event.get_function_responses()]
        matched = sum(any((r.id,r.name)==(c.id,c.name) for c in calls) for r in replies)
        print(f"request {request} packet {case['packet']} revision {revision}")
        print(f"indexed {index[str(revision)]['file']} | calls {len(calls)} | matched {matched}")
    finally:
        await service.close()
    address = (folder / "business.sqlite").resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(address, uri=True) as db:
        rows = db.execute(
            "SELECT rowid, revision, approval, receipt FROM filed WHERE request=?",
            (request,)).fetchall()
    print("business rows", len(rows))
    for number, rev, approval, receipt in rows:
        print(f"row {number} revision {rev} approval {approval} receipt {receipt}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("workspace", type=Path)
    asyncio.run(observe(parser.parse_args().workspace))
