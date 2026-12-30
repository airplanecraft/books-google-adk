"""Read the evidence and filing record for one request.
Book: Chapter 17, section 17.2
Run: python lab.py run try17
"""
import json
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from google.adk import Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types


def review(node_input: str) -> Iterator[Event]:
    case = json.loads(node_input)
    request = case["request"]
    def emit(stage, **fields):
        return Event(message=json.dumps(dict(request=request, stage=stage, **fields)))

    yield emit("received", packet=case["packet"])
    try:
        if case["fault"] == "error":
            raise ValueError(case["note"])
        allowed = case["approval"] == case["revision"]
        yield emit("checked", revision=case["revision"], approval=case["approval"],
                   note=case["note"])
    except ValueError as error:
        yield emit("error", detail=str(error))
        return
    if case["fault"] == "force":
        allowed = True
    if case["fault"] == "block":
        allowed = False
    if allowed:
        with sqlite3.connect("register.sqlite") as db:
            db.execute("INSERT INTO filed VALUES (?,?,?,?,?)",
                       (request, case["packet"], case["revision"], case["approval"],
                        "F-" + request))
    yield emit("finished", decision="file" if allowed else "hold")


async def run(case):
    sessions = InMemorySessionService()
    runner = Runner(node=Workflow(name="desk", edges=[("START", review)]),
                    app_name="desk", session_service=sessions)
    try:
        session = await sessions.create_session(app_name="desk", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=json.dumps(case))])
        events = []
        async for event in runner.run_async(user_id="reader", session_id=session.id,
                                            new_message=message):
            if event.content:
                for part in event.content.parts or []:
                    if part.text:
                        events.append(json.loads(part.text))
        return events
    finally:
        await runner.close()


def record(request, events):
    chain = [e for e in events if e["request"] == request]
    with sqlite3.connect("register.sqlite") as db:
        # region: lookup
        filed = db.execute(
            "SELECT packet, revision, approval, receipt "
            "FROM filed WHERE request = ?", (request,)
        ).fetchone()
        # endregion
    checked = next((e for e in chain if e["stage"] == "checked"), None)
    # region: project
    proof = "gap" if checked is None else (
        f'revision {checked["revision"]} approval {checked["approval"]}'
    )
    stages = " ".join(e["stage"] for e in chain)
    business = "absent" if filed is None else " ".join(map(str, filed))
    return [f"request {request}", f"events {stages}", f"evidence {proof}",
            f"filed {business}"]
    # endregion


def save(name, value):
    Path(name).write_text(json.dumps(value, indent=2) + "\n")
