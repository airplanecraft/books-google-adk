"""Read a packet and report its status in separate steps.
Book: Chapter 2, section 2.1
Run: python ch02/start.py
"""
import asyncio
from collections.abc import Iterator

from google.adk import Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types

# region: read
registry = {"P7": "filed", "P12": "filed"}


def read(node_input: str) -> dict:
    print("read", node_input, flush=True)
    return {"code": node_input,
            "status": registry.get(node_input, "missing")}
# endregion


# region: report
def report(node_input: dict) -> Iterator[Event]:
    record = node_input
    code = record["code"]
    status = record["status"]
    yield Event(message=f"report {code} {status}")


workflow = Workflow(
    name="intake",
    edges=[("START", read, report)],
)
# endregion


# region: run
async def collect(code: str) -> list[str]:
    sessions = InMemorySessionService()
    runner = Runner(node=workflow, app_name="lab",
                    session_service=sessions)
    rows = []
    identifiers = []
    try:
        session = await sessions.create_session(
            app_name="lab", user_id="reader")
        message = types.Content(
            role="user", parts=[types.Part(text=code)])
        events = runner.run_async(
            user_id="reader", session_id=session.id,
            new_message=message)
        async for event in events:
            identity = event.invocation_id
            if identity not in identifiers:
                identifiers.append(identity)
            number = identifiers.index(identity) + 1
            if event.content:
                for part in event.content.parts or []:
                    if part.text:
                        print(f"run {number}", part.text)
                        rows.append(part.text)
        return rows
    finally:
        await runner.close()
# endregion


def execute(code: str) -> list[str]:
    return asyncio.run(collect(code))


if __name__ == "__main__":
    execute("P7")
