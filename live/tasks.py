"""Build four independent probes with fictional cases.
Book: Chapter 7, section 7.4
Run: python -m live.run
"""
from google.adk import Agent
from google.adk.tools import AgentTool
from pydantic import BaseModel, ConfigDict

from ch05.start import lookup
from ch07.start import packet

CASES = {"04": ["P07", "P8"], "05": ["P7", "P8", "P9"],
         "06": ["A", "B"], "07": ["consult", "transfer"]}


class Reading(BaseModel):
    model_config = ConfigDict(strict=True)
    case: str
    revision: int
    value: str


def task(chapter, case, model):
    if chapter == "04":
        return Agent(name="intake", model=model, instruction=(
            "Reply with only received followed by one space and the exact packet ID. "
            "Preserve all digits.")), f"Please acknowledge packet {case}."
    if chapter == "05":
        return Agent(name="intake", model=model, tools=[lookup], instruction=(
            "Call lookup once using the exact packet ID. Reply with the status only. "
            "If available, append one space and the numeric quantity.")), f"Check stock for {case}."
    if chapter == "06":
        return Agent(name="intake", model=model, output_schema=Reading, instruction=(
            "Extract the case identifier, integer revision and device label as value.")), (
                f"Case P7. Revision 2. The invoice lists device {case}.")
    desk = Agent(name="desk", model=model, description="Compare form and invoice device labels.",
                 instruction="Compare the labels. Reply only conflict if different, otherwise match.")
    if case == "consult":
        return Agent(name="intake", model=model, tools=[AgentTool(agent=desk)], instruction=(
            "Consult desk once with the exact complete packet as request. "
            "Relay its one-word answer unchanged.")), packet("P7")
    return Agent(name="intake", model=model, sub_agents=[desk],
                 instruction="Immediately transfer the packet to desk for comparison."), packet("P7")
