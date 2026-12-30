"""Validate the two local sources and publish their joint route.
Book: Chapter 15, section 15.1
Run: python ch15/intake.py
"""
import asyncio
import json
from pathlib import Path

from google.adk import Context, Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import node
from google.genai import types


@node
async def read_source(node_input: dict) -> dict:
    row = dict(node_input)
    raw = row["raw"]
    row["value"] = None
    if isinstance(raw, str):
        words = raw.lower().split()
        if words[:-1] in (["device"], ["amended", "device"]):
            if words[-1] in ("a", "b"):
                row["value"] = words[-1].upper()
    return row


# region: join
@node(rerun_on_resume=True)
async def reconcile(ctx: Context, node_input: str):
    packet = json.loads(node_input)
    calls = [ctx.run_node(read_source, node_input=row, use_sub_branch=True)
             for row in packet["rows"]]
    rows = [await call for call in asyncio.as_completed(calls)]
    sources = sorted(row["source"] for row in rows)
    values = {row["value"] for row in rows}
    if None in values:
        route = "fault"
    elif sources != ["form", "invoice"]:
        route = "incomplete"
    elif len(values) != 1:
        route = "review"
    else:
        route = "await_signature"
    yield Event(state={"rows": rows, "route": route}, message=route)
# endregion


async def inspect_packet(folder: Path, code: str, revision: int) -> tuple:
    fixtures = json.loads((folder / "input.json").read_text())
    rows = [dict(case=code, revision=revision, source=source, raw=raw)
            for source, raw in fixtures[str(revision)].items()]
    service = InMemorySessionService()
    graph = Workflow(name="intake", edges=[("START", reconcile)])
    runner = Runner(node=graph, app_name="intake", session_service=service)
    identity = dict(app_name="intake", user_id="reader")
    try:
        session = await service.create_session(**identity)
        message = types.Content(role="user", parts=[
            types.Part(text=json.dumps({"rows": rows}))])
        async for _ in runner.run_async(user_id="reader", session_id=session.id,
                                        new_message=message):
            pass
        saved = await service.get_session(**identity, session_id=session.id)
        return saved.state["route"], sorted(saved.state["rows"],
                                            key=lambda row: row["source"])
    finally:
        await runner.close()
