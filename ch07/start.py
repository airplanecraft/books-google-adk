"""Extract and compare claims from two local slips.
Book: Chapter 7, section 7.1
Run: python lab.py run try07
"""
import asyncio
import json
import re
from collections.abc import Iterator
from pathlib import Path

from google.adk import Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types
from pydantic import BaseModel, ConfigDict, Field, ValidationError


# region: schema
class Claim(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    packet: str
    units: int = Field(ge=0)
# endregion


# region: extract
def extract(text):
    match = re.fullmatch(r"(P[0-9]+) slip [AB]: ([0-9]+) units", text)
    if match is None:
        raise ValueError("Expected a packet, slip letter and unit count.")
    packet, digits = match.groups()
    return {"packet": packet, "units": int(digits)}
# endregion


# region: compare
def compare(left, right):
    if left is None or right is None:
        return "incomplete"
    return "agree" if left == right else "conflict"
# endregion


def inspect_claims(action):
    slips = json.loads(Path("slips.json").read_text())
    claims = []
    rows = []
    for slip in slips:
        ref = f"{slip['source']}@{slip['revision']}"
        candidate = extract(slip["text"])
        if slip["source"] == "B" and action in ("wrong-type", "missing"):
            if action == "missing":
                del candidate["units"]
            else:
                candidate["units"] = str(candidate["units"])
        rows.extend([f"original {ref} | {slip['text']}",
                     f"candidate {ref} | {json.dumps(candidate)}"])
        try:
            claim = Claim.model_validate(candidate)
        except ValidationError as error:
            issue = error.errors()[0]
            rows.append(f"reject {ref} {issue['loc'][0]} {issue['type']}")
        else:
            rows.append(f"accepted {ref} {claim.packet} units={claim.units}")
            claims.append(claim)
    if len(claims) != 2:
        rows.append("units decision=incomplete")
    elif claims[0].packet != claims[1].packet:
        rows.append("units decision=different-packets")
    else:
        rows.append("units decision=" + compare(claims[0].units, claims[1].units))
    return rows


def inspect(node_input: str) -> Iterator[Event]:
    if node_input == "identifiers":
        originals = ["007", "7"]
        rows = [f"raw={x!r} integer-v0={int(x)} identity-v1={x!r}" for x in originals]
        rows.extend([f"integer-v0={compare(*map(int, originals))}",
                     f"identity-v1={compare(*originals)}"])
    elif node_input in ("address", "address-pair"):
        left = "14 Elm St"
        right = None if node_input == "address" else "41 Elm St"
        rows = [f"delivery A={left!r} B={right!r}",
                "address decision=" + compare(left, right)]
    elif node_input in ("demo", "baseline", "missing", "wrong-type"):
        rows = inspect_claims(node_input)
    else:
        raise ValueError("Unknown action: " + node_input)
    for row in rows:
        yield Event(message=row)


async def collect(action):
    sessions = InMemorySessionService()
    workflow = Workflow(name="evidence", edges=[("START", inspect)])
    runner = Runner(node=workflow, app_name="lab", session_service=sessions)
    try:
        session = await sessions.create_session(app_name="lab", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=action)])
        rows = []
        async for event in runner.run_async(user_id="reader", session_id=session.id,
                                            new_message=message):
            if event.content:
                rows.extend(part.text for part in event.content.parts or [] if part.text)
        return rows
    finally:
        await runner.close()


def execute(action: str) -> list[str]:
    return asyncio.run(collect(action))
