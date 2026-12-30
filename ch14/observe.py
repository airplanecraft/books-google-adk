"""Read a saved review without sending another event.
Book: Chapter 14, section 14.3
Run: python ch14/observe.py work/try14 case-7
"""
import argparse
import asyncio
import json
from pathlib import Path
import sqlite3

from google.adk.sessions.sqlite_session_service import SqliteSessionService


# region: tables
def tables(path):
    address = path.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(address, uri=True)
    try:
        query = "SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name"
        return [row[0] for row in connection.execute(query)]
    finally:
        connection.close()
# endregion


async def observe(folder, case):
    path = folder / "session.sqlite"
    names = tables(path)
    print("SQLite tables:", ", ".join(names))
    store = SqliteSessionService(db_path=str(path))
    try:
        session = await store.get_session(app_name="desk", user_id="reader",
                                          session_id=case)
        if session is None:
            print("No session for this identity")
            return
        calls = [c for e in session.events for c in e.get_function_calls()
                 if c.name == "adk_request_input"]
        responses = [r for e in session.events for r in e.get_function_responses()
                     if r.name == "adk_request_input"]
        print("saved calls:", len(calls), "saved responses:", len(responses))
        print("submitted:", session.state["submitted"],
              "status:", session.state.get("status", "absent"))
        index = json.loads((folder / "index.json").read_text())
        version = index[case]["version"]
        print("indexed file:", f"evidence/v{version}.txt")
    finally:
        await store.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("case")
    args = parser.parse_args()
    asyncio.run(observe(args.folder, args.case))
