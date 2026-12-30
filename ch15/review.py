"""Persist a pending request and resume its exact ADK call.
Book: Chapter 15, section 15.3
Run: python ch15/review.py
"""
from pathlib import Path

from google.adk import Context, Event, Runner, Workflow
from google.adk.events import RequestInput
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.adk.workflow import node
from google.genai import types


# region: pause
@node(rerun_on_resume=True)
async def review(ctx: Context):
    request = ctx.state["request"]
    if request not in ctx.resume_inputs:
        yield RequestInput(interrupt_id=request, message="Review this revision")
        return
    decision = ctx.resume_inputs[request]
    yield Event(state={"opinion": decision}, message=decision)
# endregion


async def opinion(folder: Path, code: str, revision: int, action: str) -> str:
    request = f"{code}-r{revision}"
    service = SqliteSessionService(db_path=str(folder / "sessions.db"))
    graph = Workflow(name="reviewer", edges=[("START", review)])
    runner = Runner(node=graph, app_name="claims", session_service=service)
    identity = dict(app_name="claims", user_id="reader", session_id=request)
    try:
        session = await service.get_session(**identity)
        if session is None:
            if action != "open":
                return "unopened"
            await service.create_session(**identity, state={"request": request})
            part = types.Part(text="review")
        elif "opinion" in session.state:
            return session.state["opinion"]
        else:
            calls = [call for event in session.events
                     for call in event.get_function_calls()
                     if call.name == "adk_request_input"]
            if len(calls) != 1:
                raise ValueError("Expected one outstanding review call")
            if action in ("open", "lookup"):
                return "pending"
            call = calls[0]
            response = types.FunctionResponse(id=call.id, name=call.name,
                                              response={"result": action})
            part = types.Part(function_response=response)
        message = types.Content(role="user", parts=[part])
        async for _ in runner.run_async(user_id="reader", session_id=request,
                                        new_message=message):
            pass
        saved = await service.get_session(**identity)
        if "opinion" in saved.state:
            return saved.state["opinion"]
        assert any(call.name == "adk_request_input" for event in saved.events
                   for call in event.get_function_calls())
        return "pending"
    finally:
        await runner.close()
        await service.close()
