"""Issue fixed routing decisions using the messages ADK delivers.
Book: Chapter 9, section 9.2
Run: python lab.py run try09
"""
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.genai import types


class DeskClosed(Exception):
    """The fixture stopped before the specialist could answer."""


class Script(BaseLlm):
    route: str
    specialist: bool = False
    closed: bool = False

    async def generate_content_async(self, llm_request, stream=False):
        messages = llm_request.contents
        if self.specialist:
            if self.closed:
                raise DeskClosed("desk unavailable")
            text = next(part.text for message in messages
                        for part in message.parts or [] if part.text and "form=" in part.text)
            fields = dict(word.split("=", 1) for word in text.split() if "=" in word)
            answer = "match" if fields["form"] == fields["invoice"] else "conflict"
            part = types.Part(text=answer)
        elif self.route == "transfer":
            part = types.Part.from_function_call(
                name="transfer_to_agent", args={"agent_name": "desk"})
        else:
            replies = [p.function_response for message in messages
                       for p in message.parts or [] if p.function_response]
            if replies:
                part = types.Part(text=replies[-1].response["result"])
            else:
                text = messages[-1].parts[0].text
                request = " ".join(text.split()[:4])
                part = types.Part.from_function_call(name="desk", args={"request": request})
        yield LlmResponse(content=types.Content(role="model", parts=[part]))
