"""Store a review request and consume its matched response.
Book: Chapter 11, section 11.2
Run: python lab.py run try11 --action start
"""
import json
from pathlib import Path

from google.adk import Context, Event, Runner, Workflow
from google.adk.events import RequestInput
from google.adk.workflow import node
from google.genai import types

APP = "desk"
USER = "local"


# region: review
@node(rerun_on_resume=True)
async def review(ctx: Context):
    saved = ctx.state["snapshot"]
    key = ctx.state["request_key"]
    if key not in ctx.resume_inputs:
        yield RequestInput(interrupt_id=key, message=f"Review {saved['case']}")
        return
    current = json.loads(Path(ctx.state["source"]).read_text())
    decision = ctx.resume_inputs[key]
    if current != saved:
        status = "stale"
    else:
        status = "ready" if decision == "accept" else "hold"
    state = {"status": status, "decision": decision,
             "checked": current["revision"]}
    if status == "ready":
        state["handoff"] = [saved["case"], saved["revision"]]
    yield Event(state=state, message=status)
# endregion


def address(ticket):
    return dict(app_name=APP, user_id=USER, session_id=ticket)


async def index(store):
    sessions = await store.list_sessions(app_name=APP, user_id=USER)
    ordered = sorted(sessions.sessions, key=lambda session: session.id)
    return {session.id: session.state for session in ordered}


async def run_part(store, ticket, part):
    flow = Workflow(name=APP, edges=[("START", review)])
    runner = Runner(node=flow, session_service=store, app_name=APP)
    try:
        async for _ in runner.run_async(
            user_id=USER, session_id=ticket,
            new_message=types.Content(role="user", parts=[part]),
        ):
            pass
    finally:
        await runner.close()


def requests(session):
    return [call for event in session.events
            for call in event.get_function_calls()
            if call.name == "adk_request_input"]


# region: response
def response(call, decision):
    return types.Part(function_response=types.FunctionResponse(
        id=call.id, name=call.name, response={"result": decision},
    ))
# endregion
