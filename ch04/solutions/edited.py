"""Inspect a local model request and the resulting event.
Book: Chapter 4, section 4.1
Run: python lab.py run try04 --code P7
"""
import asyncio

from google.adk import Runner
from google.adk.agents import LlmAgent
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.adk.sessions import InMemorySessionService
from google.genai import types
from pydantic import Field


# region: model
class FixedReply(BaseLlm):
    observations: list[str] = Field(default_factory=list)

    async def generate_content_async(self, llm_request, stream=False):
        instruction = llm_request.config.system_instruction
        for line in instruction.splitlines():
            if line.startswith("Desk:"):
                self.observations.append(f"instruction {line}")
        latest = llm_request.contents[-1]
        self.observations.append(f"message {latest.role} {latest.parts[0].text}")
        content = types.Content(role="model", parts=[types.Part(text="received")])
        yield LlmResponse(content=content)
# endregion


# region: agent
INSTRUCTION = "Desk: repeat the packet number."


def build_agent(model):
    if not isinstance(model, FixedReply):
        raise ValueError("Supply the local FixedReply instance.")
    return LlmAgent(name="intake", model=model, instruction=INSTRUCTION)
# endregion


async def inspect_packet(code):
    model = FixedReply(model="local")
    agent = build_agent(model)
    store = InMemorySessionService()
    runner = Runner(node=agent, session_service=store, app_name="desk")
    try:
        session = await store.create_session(app_name="desk", user_id="clerk")
        # region: message
        message = types.Content(role="user", parts=[types.Part(text=code)])
        rows = []
        async for event in runner.run_async(
            user_id="clerk", session_id=session.id, new_message=message
        ):
            if event.content and event.content.role == "model":
                for part in event.content.parts or []:
                    if part.text:
                        rows.append(f"event {event.author} {part.text}")
        # endregion
        return [*model.observations, *rows]
    finally:
        await runner.close()


def execute(code: str) -> list[str]:
    return asyncio.run(inspect_packet(code))
