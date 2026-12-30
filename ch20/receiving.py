"""Run an offline receiving session and store its accepted snapshot.
Book: Chapter 20, section 20.3
Run: python lab.py run try20 --action replay
"""
import asyncio
import json
import sqlite3
from pathlib import Path

from google.adk import Context, Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import node
from google.genai import types


def load(action):
    catalog = json.loads(Path("orders.json").read_text())
    case = catalog[action]
    order = catalog["orders"][case["order"]]
    events = [catalog["events"][key] for key in case["events"]]
    return order, events


# region: commit
def commit(db, order, route, total):
    if route != "complete" or total != order["ordered"]:
        return "-"
    receipt = f'{order["id"]}-r{order["revision"]}'
    with db:
        db.execute("INSERT OR IGNORE INTO received VALUES (?, ?, ?, ?)",
                   (order["id"], order["revision"], total, receipt))
        saved = db.execute(
            "SELECT units, receipt FROM received WHERE id=? AND revision=?",
            (order["id"], order["revision"])
        ).fetchone()
        if saved != (total, receipt):
            raise ValueError("Stored result differs")
    return saved[1]
# endregion


async def evaluate(order, events, reconcile):
    @node
    async def review(ctx: Context):
        route, total = reconcile(ctx.state["order"], ctx.state["deliveries"])
        yield Event(state={"route": route, "units": total}, message=route)

    runner = Runner(app_name="dock", session_service=InMemorySessionService(),
                    node=Workflow(name="dock", edges=[("START", review)]))
    identity = dict(app_name="dock", user_id="receiver", session_id="inspection")
    try:
        await runner.session_service.create_session(**identity, state=dict(order=order, deliveries=events))
        result = None
        async for event in runner.run_async(user_id="receiver", session_id="inspection",
                new_message=types.Content(role="user", parts=[types.Part(text="inspect")])):
            if "route" in event.actions.state_delta:
                result = event.actions.state_delta["route"], event.actions.state_delta.get("units")
        if result is None:
            raise ValueError("Missing review event")
        return result
    finally:
        await runner.close()


def run(action, units, reconcile):
    if action == "demo":
        order, events = load("baseline")
        route, _ = asyncio.run(evaluate(order, events, reconcile))
        return [f'Dock {order["id"]} | requested {order["ordered"]} each',
                f'input messages {len(events)} | starter route {route}']
    order, events = load(action)
    first = next((event for event in events if event["kind"] == "arrive"), None)
    probe = units(first, order) if first else None
    route, total = asyncio.run(evaluate(order, events, reconcile))
    db = sqlite3.connect("dock.sqlite")
    try:
        db.execute("""CREATE TABLE IF NOT EXISTS received
            (id TEXT, revision INTEGER, units INTEGER, receipt TEXT, PRIMARY KEY(id, revision))""")
        receipt = commit(db, order, route, total)
        count, = db.execute("SELECT count(*) FROM received WHERE id=? AND revision=?",
                            (order["id"], order["revision"])).fetchone()
        return [f'order {order["id"]} revision {order["revision"]} | messages {len(events)}',
                f'first arrival units {probe} | active units {total}',
                f'route {route} | receipt {receipt} | rows for revision {count}']
    finally:
        db.close()
