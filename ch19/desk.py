"""Trusted resources for a one-operator claims desk.
Book: Chapter 19, section 19.3
Run: python lab.py run try19 --action inspect
"""
import asyncio
from pathlib import Path
import sqlite3

from google.adk import Context, Event, Runner, Workflow
from google.adk.events import RequestInput
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.adk.workflow import node
from google.genai import types


from resources import Store, attach, load, read_original, save


@node(rerun_on_resume=True)
async def review(ctx: Context):
    if "sign" not in ctx.resume_inputs:
        yield RequestInput(interrupt_id="sign", message="Inspect indexed invoice")
        return
    yield Event(state={"approval": ctx.state["revision"]}, message="signed")


async def opinion(case, action, permitted):
    service = SqliteSessionService(db_path="sessions.sqlite")
    runner = Runner(app_name="claims", session_service=service,
                    node=Workflow(name="claims", edges=[("START", review)]))
    case_id = f'{case["request_id"]}-r{case["revision"]}'
    ident = dict(app_name="claims", user_id="desk", session_id=case_id)

    async def send(part):
        async for _ in runner.run_async(user_id="desk", session_id=case_id,
                new_message=types.Content(role="user", parts=[part])):
            pass

    try:
        session = await service.get_session(**ident)
        if permitted and session is None:
            await service.create_session(**ident, state={"revision": case["revision"]})
            await send(types.Part(text="review"))
            session = await service.get_session(**ident)
            call, = [c for event in session.events for c in event.get_function_calls()]
            save(f"reply-{case_id}.json", dict(session=case_id, revision=case["revision"],
                 name=call.name, id=call.id))
        if not session:
            return None, "none"
        if session.state.get("approval") is not None:
            return session.state["approval"], "signed"
        if permitted and action in ("approve", "fault", "old"):
            reply_id = load("previous.json") if action == "old" else case_id
            reply = load(f"reply-{reply_id}.json")
            call, = [c for event in session.events for c in event.get_function_calls()]
            if (reply["session"], reply["revision"], reply["id"], reply["name"]) != (
                    case_id, case["revision"], call.id, call.name):
                return None, "stale"
            await send(types.Part(function_response=types.FunctionResponse(
                id=call.id, name=call.name, response={"result": "accept"})))
            session = await service.get_session(**ident)
            return session.state["approval"], "signed"
        return None, "pending"
    finally:
        await runner.close()
        await service.close()


def run(action, decide, deliver, reader):
    initial = load("case.json")
    if action == "demo":
        return [f'intake {initial["request_id"]} packet {initial["packet"]}',
                "source synthetic | storage local"]
    if not Path("current.json").exists():
        attach(initial, initial["claimed"])
    case = load("current.json")
    if action == "correct":
        case["revision"] += 1
        attach(case, case["invoice"])
    elif action == "replace":
        save("previous.json", f'{case["request_id"]}-r{case["revision"]}')
        case["revision"] += 1
        attach(case, case["invoice"])
    elif action not in ("baseline", "inspect", "old", "approve", "fault", "retry", "denied", "lookup"):
        raise ValueError("Unknown action")
    db = sqlite3.connect("business.sqlite")
    try:
        store = Store(db)
        if action == "lookup":
            row = db.execute("SELECT receipt FROM filed WHERE request=?",
                             (case["request_id"],)).fetchone()
            return ["lookup " + (row[0] if row else "empty")]
        account = "guest" if action == "denied" else "desk"
        original = reader(case, account) if reader else None
        provisional = decide(case, original, None)
        approval, state = asyncio.run(opinion(case, action, provisional == "review"))
        route = decide(case, original, approval)
        record = deliver(store, dict(case, approval=approval), route)
        rows = db.execute("SELECT rowid, receipt FROM filed ORDER BY rowid").fetchall()
        receipt = "lost" if action == "fault" and record else record.get("receipt", "-")
        return [f'request {case["request_id"]} packet {case["packet"]} revision {case["revision"]}',
                f'original {"found" if original is not None else "absent"} | review {state}',
                f'route {route} | receipt {receipt}',
                f'business rows {len(rows)} | row {rows[0][0] if rows else "-"}']
    finally:
        db.close()
