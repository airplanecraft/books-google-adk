"""Route a packet to one terminal desk using conditional ADK edges.
Book: Chapter 11, section 11.2
Run: python lab.py run try11
"""
import asyncio
from collections.abc import Iterator

from google.adk import Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types

from policy import choose, inspect, load


# region: decide
def decide(node_input: str) -> Iterator[Event]:
    packet = load(node_input)
    states, counts = [], []
    for slot, revision in packet["expected"].items():
        response = packet["reads"].get(slot, {"error": "no-response"})
        state = inspect(slot, response, packet)
        states.append(state)
        detail = f"{slot}@{revision} {state}"
        if state == "valid":
            counts.append(response["units"])
            detail += f" units={counts[-1]}"
        yield Event(message=detail)
    route = choose(states, counts)
    yield Event(route=route, message="route " + route)
# endregion


# region: desks
def ready() -> Iterator[Event]:
    yield Event(message="end ready")


def conflict() -> Iterator[Event]:
    yield Event(message="end conflict")


def request_evidence() -> Iterator[Event]:
    yield Event(message="end request_evidence")


def investigate() -> Iterator[Event]:
    yield Event(message="end investigate")
# endregion


# region: edges
workflow = Workflow(name="routing", edges=[
    ("START", decide),
    (decide, {"ready": ready, "conflict": conflict,
              "request_evidence": request_evidence,
              "investigate": investigate}),
])
# endregion


async def collect(action: str) -> list[str]:
    sessions = InMemorySessionService()
    runner = Runner(node=workflow, app_name="lab", session_service=sessions)
    try:
        session = await sessions.create_session(app_name="lab", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=action)])
        rows = []
        async for event in runner.run_async(user_id="reader", session_id=session.id,
                                            new_message=message):
            if event.content:
                rows.extend(part.text for part in event.content.parts or [] if part.text)
        return rows
    finally:
        await runner.close()


def execute(action: str) -> list[str]:
    return asyncio.run(collect(action))
