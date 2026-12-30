"""Open and resume an isolated SQLite-backed ADK review.
Book: Chapter 16, section 16.3
Run: python lab.py demo try16
"""
from google.adk import Context, Event, Runner, Workflow
from google.adk.events import RequestInput
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.adk.workflow import node
from google.genai import types


@node(rerun_on_resume=True)
async def review(ctx: Context):
    key = ctx.state["ticket"]
    if key not in ctx.resume_inputs:
        yield RequestInput(interrupt_id=key, message="Review this order revision")
        return
    vote = ctx.resume_inputs[key]
    yield Event(state={"vote": vote}, message=vote)


async def turn(folder, code, revision, answer=None):
    store = SqliteSessionService(db_path=str(folder / "sessions.db"))
    runner = Runner(app_name="orders", session_service=store,
                    node=Workflow(name="orders", edges=[("START", review)]))
    ticket = f"{code}-r{revision}"
    ident = dict(app_name="orders", user_id="clerk", session_id=ticket)
    try:
        if answer is None:
            await store.create_session(**ident, state={"ticket": ticket})
            part = types.Part(text="inspect")
        else:
            saved = await store.get_session(**ident)
            calls = [c for e in saved.events for c in e.get_function_calls()
                     if c.name == "adk_request_input"]
            if len(calls) != 1 or "vote" in saved.state:
                raise ValueError("Expected one unanswered order review")
            call = calls[0]
            part = types.Part(function_response=types.FunctionResponse(
                id=call.id, name=call.name, response={"result": answer}))
        msg = types.Content(role="user", parts=[part])
        async for _ in runner.run_async(user_id="clerk", session_id=ticket,
                                        new_message=msg):
            pass
        saved = await store.get_session(**ident)
        if answer is None:
            assert any(c.name == "adk_request_input" for e in saved.events
                       for c in e.get_function_calls())
        return saved.state.get("vote", "pending")
    finally:
        await runner.close()
        await store.close()
