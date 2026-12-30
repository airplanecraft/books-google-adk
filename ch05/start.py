"""Trace one local stock lookup.
Book: Chapter 5, section 5.1
Run: python lab.py run try05 --code P7
"""
import asyncio
import json

from google.adk import Runner
from google.adk.agents import LlmAgent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.sessions import InMemorySessionService
from google.adk.tools import FunctionTool
from google.genai import types


# region: stock
stock_rows = {"P7": 0, "P12": 4}


class SourceDown(Exception):
    """The fixture could not read its inventory source."""


def stock(code: str) -> dict:
    """Read stock for one packet code."""
    if code == "P9":
        raise SourceDown("inventory offline")
    if code in stock_rows:
        return {"status": "available", "quantity": stock_rows[code]}
    return {"status": "missing"}
# endregion


# region: lookup
def lookup(code: str) -> dict:
    """Look up the inventory record for a packet code."""
    try:
        return stock(code)
    except SourceDown:
        return {"status": "unavailable"}
# endregion


class Script(BaseLlm):
    tool_name: str
    code: str

    async def generate_content_async(self, llm_request, stream=False):
        replies = [p.function_response for c in llm_request.contents
                   for p in c.parts or [] if p.function_response]
        if replies:
            part = types.Part(text="checked")
        else:
            part = types.Part.from_function_call(
                name=self.tool_name, args={"code": self.code})
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


async def collect(code: str) -> list[str]:
    # region: register
    tool = FunctionTool(func=lookup)
    model = Script(model="local", tool_name=tool.name, code=code)
    agent = LlmAgent(name="reader", model=model, tools=[tool])
    # endregion
    sessions = InMemorySessionService()
    runner = Runner(node=agent, app_name="lab", session_service=sessions)
    rows = []
    try:
        session = await sessions.create_session(app_name="lab", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=code)])
        # region: events
        events = runner.run_async(user_id="reader", session_id=session.id,
                                  new_message=message)
        async for event in events:
            for call in event.get_function_calls():
                rows.append(f"call {call.name} code={call.args['code']}")
            for reply in event.get_function_responses():
                data = json.dumps(reply.response, sort_keys=True)
                rows.append(f"result {reply.name} {data}")
            if event.content:
                for part in event.content.parts or []:
                    if part.text:
                        rows.append(f"text {event.author} {part.text}")
        # endregion
    except SourceDown as error:
        error.add_note("Observed events: " + ", ".join(rows))
        raise
    finally:
        await runner.close()
    return rows


def execute(code: str) -> list[str]:
    return asyncio.run(collect(code))
