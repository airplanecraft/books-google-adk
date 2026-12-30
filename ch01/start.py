"""Read the registry for one packet.
Book: Chapter 1, section 1.3
Run: python ch01/start.py
"""
import asyncio
from collections.abc import Iterator

from google.adk import Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types

# region: register
registry = {"P7": "filed", "P12": "filed"}
# endregion


def search(node_input: str) -> Iterator[Event]:
    record = {"code": node_input, "found": node_input in registry}
    yield Event(state=record, message=node_input)


async def collect(code: str) -> list[str]:
    workflow = Workflow(name="search", edges=[("START", search)])
    sessions = InMemorySessionService()
    runner = Runner(node=workflow, app_name="lab", session_service=sessions)
    rows = []
    try:
        session = await sessions.create_session(app_name="lab", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=code)])
        async for event in runner.run_async(user_id="reader", session_id=session.id,
                                            new_message=message):
            update = event.actions.state_delta
            if "found" in update:
                row = f"{event.author} code={update['code']} found={update['found']}"
                print(row)
                rows.append(row)
        return rows
    finally:
        await runner.close()


def execute(code: str) -> list[str]:
    return asyncio.run(collect(code))


if __name__ == "__main__":
    execute("P7")
