"""Compare a consultation with a handoff for one packet.
Book: Chapter 9, section 9.2
Run: python lab.py run try09
"""
import asyncio
import json
from pathlib import Path

from google.adk import Agent, Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import AgentTool
from google.genai import types

from offline import DeskClosed, Script


def build(route: str, closed: bool) -> Agent:
    desk = Agent(name="desk", description="Compare form and invoice labels.",
                 model=Script(model="local", route=route, specialist=True, closed=closed))
    model = Script(model="local", route=route)
    # region: register
    if route == "consult":
        return Agent(name="intake", model=model, tools=[AgentTool(agent=desk)])
    return Agent(name="intake", model=model, sub_agents=[desk])
    # endregion


async def collect(route: str, closed: bool) -> list[str]:
    packet = json.loads(Path("packet.json").read_text())
    text = "{packet} revision={revision} form={form} invoice={invoice} contact={contact}".format(**packet)
    runner = Runner(node=build(route, closed), app_name="lab",
                    session_service=InMemorySessionService())
    rows = []
    final = None
    try:
        session = await runner.session_service.create_session(app_name="lab", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=text)])
        async for event in runner.run_async(user_id="reader", session_id=session.id,
                                            new_message=message):
            for call in event.get_function_calls():
                rows.append(f"call {event.author} {call.name} {json.dumps(call.args, sort_keys=True)}")
            for response in event.get_function_responses():
                rows.append(f"result {response.name} {json.dumps(response.response, sort_keys=True)}")
            # region: final
            if event.is_final_response() and event.content:
                for part in event.content.parts or []:
                    if part.text:
                        final = f"{event.author} {part.text}"
            # endregion
    except DeskClosed as error:
        rows.append(f"interrupted: {error}")
    finally:
        await runner.close()
    rows.append(f"final {final or 'absent'}")
    return rows


def execute(action: str) -> list[str]:
    modes = {"demo": ("consult", False), "baseline": ("consult", False),
             "transfer": ("transfer", False), "closed": ("transfer", True),
             "consult-closed": ("consult", True)}
    return asyncio.run(collect(*modes[action]))
