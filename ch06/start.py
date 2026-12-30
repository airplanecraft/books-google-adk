"""Measure access decisions around a local inventory read.
Book: Chapter 6, section 6.1
Run: python lab.py run try06
"""
import asyncio
import json

from google.adk import Runner
from google.adk.agents import LlmAgent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.sessions import InMemorySessionService
from google.genai import types


# region: ordinary
def apply(check, selected, requested):
    return check(selected, requested)


def matches(selected, requested):
    return selected == requested
# endregion


class Script(BaseLlm):
    requested: str

    async def generate_content_async(self, llm_request, stream=False):
        replied = any(p.function_response for message in llm_request.contents
                      for p in message.parts or [])
        part = (types.Part(text="checked") if replied else
                types.Part.from_function_call(name="lookup",
                                              args={"code": self.requested}))
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


async def observe(selected, requested, direct=False):
    inventory = {"P7": 0, "P12": 4}
    counts = dict(calls=0, body=0, reads=0)
    rows = [f"selected={selected} requested={requested}"]

    # region: resource
    def stock(code):
        if code != selected:
            return {"status": "denied"}
        counts["reads"] += 1
        if code in inventory:
            return {"status": "available", "quantity": inventory[code]}
        return {"status": "missing"}
    # endregion

    def lookup(code: str) -> dict:
        """Read stock for the selected packet."""
        counts["body"] += 1
        return stock(code)

    # region: guard
    def guard(tool, args, tool_context):
        if args.get("code") != selected:
            return {"status": "denied"}
        return None
    # endregion

    if direct:
        response = stock(requested)
        rows.append("direct stock " + json.dumps(response, sort_keys=True))
    else:
        # region: register
        agent = LlmAgent(name="reader", tools=[lookup],
                         model=Script(model="local", requested=requested),
                         before_tool_callback=guard)
        # endregion
        sessions = InMemorySessionService()
        runner = Runner(node=agent, app_name="lab", session_service=sessions)
        try:
            session = await sessions.create_session(app_name="lab", user_id="reader")
            message = types.Content(role="user", parts=[types.Part(text="check")])
            async for event in runner.run_async(user_id="reader", session_id=session.id,
                                                new_message=message):
                for call in event.get_function_calls():
                    counts["calls"] += 1
                    rows.append(f"call {call.name} code={call.args['code']!r}")
                for reply in event.get_function_responses():
                    rows.append(f"result {reply.name} " + json.dumps(reply.response, sort_keys=True))
        finally:
            await runner.close()
    rows.append("counts " + " ".join(f"{k}={v}" for k, v in counts.items()))
    return rows


def execute(action: str) -> list[str]:
    cases = {"baseline": ("P7", "P7"), "demo": ("P8", "P7"),
             "blocked": ("P8", "P7"), "missing": ("P8", "P8"),
             "direct-block": ("P8", "P7", True), "direct-allow": ("P7", "P7", True),
             "other-block": ("P7", "P12"), "other-allow": ("P12", "P12")}
    if action not in cases:
        raise ValueError(f"Choose an action from {list(cases)}")
    return asyncio.run(observe(*cases[action]))
