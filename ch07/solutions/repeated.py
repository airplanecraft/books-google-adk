"""Diagnose a second consultation and verify the repaired route.
Book: Chapter 7, section 7.1
Run: python ch07/solutions/repeated.py
"""
import asyncio

from google.adk import Agent, Runner
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.sessions import InMemorySessionService
from google.adk.tools import AgentTool
from google.genai import types


# region: scope
def packet(code):
    return f"{code} revision=1 form=A invoice=B"


def specialist(model):
    return Agent(name="desk", model=model,
                 description="Compare the two supplied device labels.",
                 instruction="Report any conflict. Leave the labels alone.")
# endregion


class Script(BaseLlm):
    route: str
    evidence: str

    async def generate_content_async(self, llm_request, stream=False):
        responses = [part.function_response for item in llm_request.contents
                     for part in item.parts or [] if part.function_response]
        if self.route == "read":
            part = types.Part(text="device conflict")
        elif responses:
            if "device conflict" not in str(responses[-1].response):
                raise ValueError("Expected a specialist finding.")
            part = types.Part(text="device conflict")
        elif self.route == "consult":
            part = types.Part.from_function_call(
                name="desk", args={"request": self.evidence})
        else:
            part = types.Part.from_function_call(
                name="transfer_to_agent", args={"agent_name": "desk"})
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


# region: routes
def build(route, evidence):
    desk = specialist(Script(model="local", route="read", evidence=evidence))
    model = Script(model="local", route=route, evidence=evidence)
    if route == "consult":
        return Agent(name="intake", model=model, tools=[AgentTool(agent=desk)])
    return Agent(name="intake", model=model, sub_agents=[desk])
# endregion


async def observe(route, evidence):
    store = InMemorySessionService()
    runner = Runner(node=build(route, evidence), app_name="lab", session_service=store)
    try:
        session = await store.create_session(app_name="lab", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=evidence)])
        events = [e async for e in runner.run_async(
            user_id="reader", session_id=session.id, new_message=message)]
    finally:
        await runner.close()
    rows = [f"route {route}"]
    for event in events:
        for call in event.get_function_calls():
            argument = next(iter(call.args.values()))
            rows.append(f"call {event.author} {call.name} {argument}")
        for reply in event.get_function_responses():
            if reply.name == "desk":
                rows.append(f"returned {reply.name} {reply.response['result']}")
    # region: final
    last = events[-1]
    rows.append(f"answer {last.author} {last.content.parts[0].text}")
    # endregion
    return rows


def execute(code: str) -> list[str]:
    evidence = packet(code)
    rows = [evidence]
    for route in ("consult", "consult"):
        rows.extend(asyncio.run(observe(route, evidence)))
    return rows


if __name__ == "__main__":
    from pathlib import Path
    from runpy import run_path

    chapter = Path(__file__).resolve().parents[1]
    verify = run_path(str(chapter / "check.py"))["verify"]
    repaired = run_path(str(chapter / "start.py"))["execute"]
    code = "P07"
    for run in (execute, repaired):
        rows = run(code)
        print(*rows, sep="\n")
        print("Verified" if verify(code, rows) else "Rejected", code)
