"""Collect real events from a local, deterministic ADK model.
Book: Chapter 18, section 18.1
Run: python lab.py run try18
"""
from google.adk import Runner
from google.adk.agents import LlmAgent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.sessions import InMemorySessionService
from google.genai import types


class Script(BaseLlm):
    steps: list[tuple[str, str]]

    async def generate_content_async(self, llm_request, stream=False):
        count = sum(1 for content in llm_request.contents
                    for part in content.parts or [] if part.function_response)
        if count < len(self.steps):
            name, code = self.steps[count]
            part = types.Part.from_function_call(name=name, args={"code": code})
        else:
            part = types.Part(text="review complete")
        yield LlmResponse(content=types.Content(role="model", parts=[part]))


def lookup(code: str) -> dict:
    """Look for the packet in the local register."""
    return {"found": code == "P7"}


def inspect_seal(code: str) -> dict:
    """Inspect the packet seal in the local register."""
    return {"intact": code == "P7"}


async def collect(steps, message):
    agent = LlmAgent(name="reviewer", tools=[lookup, inspect_seal],
                     model=Script(model="local", steps=steps))
    sessions = InMemorySessionService()
    runner = Runner(node=agent, app_name="lab", session_service=sessions)
    calls, replies = [], []
    try:
        session = await sessions.create_session(app_name="lab", user_id="reader")
        events = runner.run_async(user_id="reader", session_id=session.id,
                                  new_message=message)
        # region: events
        async for event in events:
            calls.extend(event.get_function_calls())
            replies.extend(event.get_function_responses())
        # endregion
        return calls, replies
    finally:
        await runner.close()
