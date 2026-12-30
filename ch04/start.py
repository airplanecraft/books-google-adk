"""Inspect the requests ADK sends to a fixed model.
Book: Chapter 4, section 4.2
Run: python lab.py run try04
"""
import asyncio

from google.adk import Runner
from google.adk.agents import LlmAgent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.sessions import InMemorySessionService
from google.genai import types


# region: fixed
class FixedReply(BaseLlm):
    seen: list[str]

    async def generate_content_async(self, llm_request, stream=False):
        guidance = llm_request.config.system_instruction
        self.seen.append("instruction " + guidance.splitlines()[0])
        for content in llm_request.contents:
            for part in content.parts or []:
                if part.text:
                    self.seen.append(f"{content.role} {part.text}")
        part = types.Part(text="Received.")
        yield LlmResponse(content=types.Content(role="model", parts=[part]))
# endregion


async def collect(action: str) -> list[str]:
    guide = "Record the packet."
    if action == "revise":
        guide = "Summarize the packet."
    code = "P12" if action in {"transfer", "isolate"} else "P7"
    if action == "no-double":
        raise ValueError("Local model required. No runner started.")
    # region: agent
    model = FixedReply(model="local", seen=[])
    agent = LlmAgent(name="clerk", model=model, instruction=guide)
    sessions = InMemorySessionService()
    runner = Runner(node=agent, app_name="lab", session_service=sessions)
    # endregion
    rows = []

    async def new_session():
        return await sessions.create_session(app_name="lab", user_id="reader")

    async def send(session, text):
        # region: send
        message = types.Content(role="user", parts=[types.Part(text=text)])
        events = runner.run_async(user_id="reader", session_id=session.id,
                                  new_message=message)
        async for event in events:
            if event.content and event.author == agent.name:
                for part in event.content.parts or []:
                    if part.text:
                        rows.extend(model.seen)
                        model.seen.clear()
                        rows.append("reply " + part.text)
        # endregion

    try:
        session = await new_session()
        rows.append("request 1")
        await send(session, "Inspect " + code)
        if action in {"history", "fresh", "transfer", "isolate"}:
            if action in {"fresh", "isolate"}:
                session = await new_session()
            rows.append("request 2")
            await send(session, "Which packet?")
        return rows
    finally:
        await runner.close()


def execute(action: str) -> list[str]:
    if action not in {"baseline", "demo", "revise", "history", "fresh",
                      "transfer", "isolate", "no-double"}:
        raise ValueError("Unknown chapter 4 action.")
    return asyncio.run(collect(action))
