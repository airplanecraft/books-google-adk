"""Collect source reads using dynamic ADK children.
Book: Chapter 12, section 12.2
Run: python lab.py run try12
"""
import asyncio
import json
from pathlib import Path

from google.adk import Context, Event, Runner, Workflow
from google.adk.workflow import node
from google.adk.sessions import InMemorySessionService
from google.genai import types

from merge import combine


async def collect(action: str) -> list[str]:
    packet = json.loads(Path("slips.json").read_text())
    slots = list(packet["expected"])
    order = list(reversed(slots)) if action == "reverse" else slots
    pending = set(slots)
    started = asyncio.Event()
    released = {slot: asyncio.Event() for slot in slots}
    rows = []
    results = {}

    # region: read
    async def read(node_input: str) -> dict:
        slot = node_input
        pending.remove(slot)
        rows.append("start " + slot)
        if not pending:
            started.set()
        if action != "serial":
            await started.wait()
            index = order.index(slot)
            if index:
                await released[order[index - 1]].wait()
        try:
            if action == "timeout" and slot == "B":
                await asyncio.wait_for(asyncio.Event().wait(), 0.02)
            reply = packet["reads"].get(slot, {"error": "no-response"})
        except TimeoutError:
            reply = {"error": "timeout"}
        rows.append("finish " + slot)
        released[slot].set()
        return {"reply": reply}
    # endregion

    # region: children
    @node(rerun_on_resume=True)
    async def dispatch(ctx: Context):
        async def collect_one(slot: str):
            result = await ctx.run_node(read, slot, run_id=slot)
            results[slot] = result["reply"]

        if action == "serial":
            for slot in slots:
                await collect_one(slot)
        else:
            async with asyncio.TaskGroup() as group:
                for slot in slots:
                    group.create_task(collect_one(slot))
        for line in combine(packet, results):
            yield Event(message=line)
    # endregion

    workflow = Workflow(name="checks", edges=[("START", dispatch)])
    sessions = InMemorySessionService()
    runner = Runner(node=workflow, app_name="lab", session_service=sessions)
    try:
        session = await sessions.create_session(app_name="lab", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=action)])
        async for event in runner.run_async(user_id="reader", session_id=session.id,
                                            new_message=message):
            if event.content:
                rows.extend(p.text for p in event.content.parts or [] if p.text)
    finally:
        await runner.close()
    return rows


def execute(action: str) -> list[str]:
    if action not in {"baseline", "demo", "serial", "reverse", "timeout"}:
        raise ValueError("Choose baseline, serial, reverse or timeout.")
    return asyncio.run(collect(action))
