"""Collect the recovery node's rows from an ADK session.
Book: Chapter 12, section 12.1
Run: python lab.py demo try12
"""
from google.adk import Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import node
from google.genai import types


async def run_local(recover, code):
    @node
    async def inspect_packet(node_input: str):
        rows = await recover(node_input)
        yield Event(state={"rows": rows}, message=rows[-1])

    sessions = InMemorySessionService()
    workflow = Workflow(name="intake", edges=[("START", inspect_packet)])
    runner = Runner(node=workflow, app_name="intake", session_service=sessions)
    ids = {"app_name": "intake", "user_id": "reader"}
    try:
        session = await sessions.create_session(**ids)
        message = types.Content(role="user", parts=[types.Part(text=code)])
        async for _ in runner.run_async(
            user_id="reader", session_id=session.id, new_message=message
        ):
            pass
        saved = await sessions.get_session(**ids, session_id=session.id)
        return saved.state["rows"]
    finally:
        await runner.close()
