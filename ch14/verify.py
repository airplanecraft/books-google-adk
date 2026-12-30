"""Check durable observations in the workspace.
Book: Chapter 14, section 14.3
Run: python lab.py check try14
"""
import asyncio
import hashlib
import json
from pathlib import Path
from google.adk.sessions.sqlite_session_service import SqliteSessionService


async def inspect(action, rows, folder):
    if action not in {"baseline", "start", "request", "wrong-db", "revise",
                      "answer", "inspect", "old-reply"}:
        return False

    def read(name):
        return json.loads((folder / name).read_text())

    if action == "wrong-db" and not (folder / "other.db").exists():
        return rows == ["stop: database absent"]
    case = read("active.json")
    db = folder / ("other.db" if action == "wrong-db" else "session.sqlite")
    if not db.is_file():
        return False
    store = SqliteSessionService(db_path=str(db))
    try:
        s = await store.get_session(app_name="desk", user_id="reader", session_id=case)
        if s is None:
            return rows == ["stop: session absent"]
        calls = [c for e in s.events for c in e.get_function_calls()
                 if c.name == "adk_request_input"]
        if len(calls) != 1:
            return rows == [f"{case}: stop, expected one pending call"]
        ref = read("index.json")[case]
        current = read("current.json")
        rev = s.state["submitted"]
        path = folder / "evidence" / f'v{ref["version"]}.txt'
        if action == "revise":
            return current > rev and rows == [f"current revision {current}"]
        if action == "request" and rows == [f"{case}: request exists"]:
            return case == f"case-{current}" and current == rev
        status = s.state.get("status")
        if status:
            responses = [r for e in s.events for r in e.get_function_responses()
                         if r.name == "adk_request_input"]
            if len(responses) != 1 or responses[0].id != calls[0].id:
                return False
            expected = "ready" if s.state["checked"] == rev else "stale"
            return (action in ("answer", "inspect", "old-reply") and status == expected
                    and rows in ([f"{case}: {status}"], [f"{case}: already {status}"]))
        if ref["revision"] != rev:
            return rows == [f"{case}: pending, revision mismatch"]
        if not path.is_file():
            result = "missing"
        elif hashlib.sha256(path.read_bytes()).hexdigest() != ref["digest"]:
            result = "changed"
        else:
            result = "verified"
        if action in ("baseline", "start", "request"):
            reply = read(f"reply-{case}.json")
            expected = {"case": case, "revision": rev, "id": calls[0].id,
                        "name": calls[0].name, "choice": "accept"}
            return (result == "verified" and reply == expected and
                    rows == [f"{case}: pending", f'original v{ref["version"]} indexed'])
        if action in ("answer", "old-reply") and result == "verified":
            chosen = "case-7" if action == "old-reply" else case
            reply = read(f"reply-{chosen}.json")
            expected = {"case": case, "revision": rev, "id": calls[0].id,
                        "name": calls[0].name, "choice": "accept"}
            mismatch = any(reply.get(k) != v for k, v in expected.items())
            return mismatch and rows == [f"{case}: pending, reply mismatch"]
        return (action == "inspect" or (action == "answer" and result != "verified")) and rows == [f"{case}: pending, original {result}"]
    finally:
        await store.close()


def verify(action, rows, folder):
    return asyncio.run(inspect(action, rows, Path(folder)))
