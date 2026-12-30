"""Run one conversation against the local packet register.
Book: Chapter 3, section 3.2
Run: python lab.py run try03
"""
import json
from pathlib import Path

from google.adk import Context, Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types


# region: update
def desk(ctx: Context, node_input: str):
    if node_input == "recall":
        value = ctx.state.get("last_seen", "empty")
        yield Event(message=f"recall {value}")
        return
    register = json.loads(Path("register.json").read_text())
    value = f"{node_input} {register.get(node_input, 'missing')}"
    yield Event(state={"last_seen": value},
                message=f"lookup {value}")
# endregion


def open_desk():
    service = InMemorySessionService()
    path = Workflow(name="intake", edges=[("START", desk)])
    runner = Runner(app_name="lab", node=path, session_service=service)
    return service, runner


# region: address
def address(user, name):
    return dict(app_name="lab", user_id=user, session_id=name)


async def create(service, user, name):
    return await service.create_session(**address(user, name))
# endregion


# region: turn
async def turn(runner, user, name, request):
    content = types.Content(role="user", parts=[types.Part(text=request)])
    rows = []
    async for event in runner.run_async(
        user_id=user, session_id=name, new_message=content
    ):
        if event.content:
            for part in event.content.parts or []:
                if part.text:
                    rows.append(f"{user}/{name} {part.text}")
    return rows
# endregion
