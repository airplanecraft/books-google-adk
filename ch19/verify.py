"""Verify the desk against reopened originals, sessions and business rows.
Book: Chapter 19, section 19.4
Run: python lab.py check try19
"""
import asyncio
import hashlib
import json
import sqlite3
from google.adk.sessions.sqlite_session_service import SqliteSessionService


async def read_session(path, case):
    store = SqliteSessionService(db_path=str(path))
    try:
        return await store.get_session(app_name="claims", user_id="desk",
                 session_id=f'{case["request_id"]}-r{case["revision"]}')
    finally:
        await store.close()


def verify(action, rows, folder):
    case = json.loads((folder / "current.json").read_text())
    key, packet, revision = (case[k] for k in ("request_id", "packet", "revision"))
    db = sqlite3.connect((folder / "business.sqlite").resolve().as_uri()+"?mode=ro", uri=True)
    try:
        filed = db.execute("SELECT rowid,request,packet,revision,approval,receipt,invoice FROM filed").fetchall()
    finally:
        db.close()
    if action == "lookup":
        matches = [r[5] for r in filed if r[1] == key]
        return rows == ["lookup " + (matches[0] if matches else "empty")]
    ref = json.loads((folder / "index.json").read_text()).get(str(revision))
    path = folder / ref["file"] if ref else None
    found = bool(action != "denied" and ref and ref["packet"] == packet and path.is_file()
                 and hashlib.sha256(path.read_bytes()).hexdigest() == ref["digest"])
    session = asyncio.run(read_session(folder / "sessions.sqlite", case))
    approval = session.state.get("approval") if session else None
    if session:
        calls = [c for event in session.events for c in event.get_function_calls()]
        replies = [r for event in session.events for r in event.get_function_responses()]
        if len(calls) != 1:
            return False
        if approval is not None:
            if (approval != revision or len(replies) != 1 or
                    (replies[0].id, replies[0].name) != (calls[0].id, calls[0].name)):
                return False
        elif replies:
            return False
    if action == "old" and approval is not None:
        return False
    if (found and json.loads(path.read_text())["amount"] == case["invoice"]
            and action in ("fault", "approve") and approval != revision):
        return False
    state = "signed" if approval is not None else "pending" if session else "none"
    if not found:
        route = "supplement"
    elif json.loads(path.read_text())["amount"] != case["invoice"]:
        if session:
            return False
        route = "correct"
    elif approval != revision:
        route = "review"
        if not session:
            return False
        if action == "old":
            state = "stale"
    else:
        route = "ready"
    if route == "ready":
        if filed != [(1,key,packet,revision,revision,"F-"+key,case["invoice"])]:
            return False
    elif filed:
        # A completed row can precede a denied read on a subsequent attempt.
        if action != "denied" or filed != [(1,key,packet,revision,revision,"F-"+key,case["invoice"])]:
            return False
    receipt = ("lost" if action == "fault" else "F-"+key) if route == "ready" else "-"
    return rows == [f"request {key} packet {packet} revision {revision}",
                    f'original {"found" if found else "absent"} | review {state}',
                    f"route {route} | receipt {receipt}",
                    f'business rows {len(filed)} | row {filed[0][0] if filed else "-"}']
