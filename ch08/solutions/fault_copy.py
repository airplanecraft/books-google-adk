"""Inject a failed form read on the otherwise matching P7 packet.
Book: Chapter 8, section 8.4
Run: python ch08/solutions/fault_copy.py
"""
import asyncio
import json
from collections.abc import Iterator

from google.adk import Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from packet import SourceDown, read, revision

# region: inputs
sources = ("form", "invoice")
offline_for = {"P10": "invoice", "P7": "form"}


def load(code: str, rows: list[str]) -> dict:
    records = []
    for source in sources:
        rows.append(f"call {source}")
        item = read(code, source, offline_for.get(code, ""))
        if item is None:
            rows.append(f"returned {source} absent")
        else:
            records.append(item)
            rows.append(f"returned {source} r{item['revision']}"
                        f" {item['value']}")
    return {"case": code, "revision": revision(code), "items": records}
# endregion


# region: decision
def decide(node_input: str) -> Iterator[Event]:
    packet = json.loads(node_input)
    current = {r["source"]: r["value"] for r in packet["items"]
               if r["case"] == packet["case"]
               and r["revision"] == packet["revision"]}
    if set(current) != set(sources):
        route = "incomplete"
    elif current["form"] != current["invoice"]:
        route = "review"
    else:
        route = "await_signature"
    yield Event(route=route, message=f"route {route}")
# endregion


# region: edges
def request_copy() -> Iterator[Event]:
    yield Event(message="end request_copy")


def compare_originals() -> Iterator[Event]:
    yield Event(message="end compare_originals")


def request_signature() -> Iterator[Event]:
    yield Event(message="end request_signature")


workflow = Workflow(name="packet_graph", edges=[
    ("START", decide),
    (decide, {"incomplete": request_copy,
              "review": compare_originals,
              "await_signature": request_signature}),
])
# endregion


async def traverse(packet: dict, rows: list[str]) -> None:
    sessions = InMemorySessionService()
    runner = Runner(node=workflow, app_name="lab", session_service=sessions)
    try:
        session = await sessions.create_session(app_name="lab", user_id="reader")
        message = types.Content(role="user", parts=[
            types.Part(text=json.dumps(packet))])
        async for event in runner.run_async(
            user_id="reader", session_id=session.id, new_message=message
        ):
            if event.content:
                rows.extend(p.text for p in event.content.parts or [] if p.text)
    finally:
        await runner.close()


# region: boundary
def execute(code: str) -> list[str]:
    rows = [f"case {code} target r{revision(code)}"]
    try:
        packet = load(code, rows)
    except SourceDown as error:
        rows.append(f"fault unfinished {error}")
        return rows
    asyncio.run(traverse(packet, rows))
    return rows
# endregion


if __name__ == "__main__":
    print(*execute("P7"), sep="\n")
