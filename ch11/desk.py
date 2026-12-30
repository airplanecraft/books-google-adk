"""Resolve a ticket in a workspace before delivering a reply.
Book: Chapter 11, section 11.3
Run: python lab.py run try11 --action answer
"""
import json
from uuid import uuid4

from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types

from engine import address, index, requests, response, run_part


def read(path):
    return json.loads(path.read_text())


def summary(states):
    rows = []
    for ticket, state in states.items():
        saved = state["snapshot"]
        rows.append(f'index {ticket} {state["status"]} '
                    f'submitted={saved["revision"]} '
                    f'checked={state.get("checked", "-")} '
                    f'decision={state.get("decision", "-")}')
        if "handoff" in state:
            code, revision = state["handoff"]
            rows.append(f"handoff {code} revision={revision}")
    return rows or ["index empty"]


async def start(store, folder, packet, states):
    code, revision = packet["case"], packet["revision"]
    ticket = f"{code}-r{revision}"
    if ticket in states or any(
        s["snapshot"]["case"] == code and s["status"] == "pending"
        for s in states.values()
    ):
        return "stop: inspect existing ticket"
    earlier = [s["snapshot"]["revision"] for s in states.values()
               if s["snapshot"]["case"] == code]
    if earlier and revision <= max(earlier):
        return "stop: revision must advance"
    if not packet.get("form") or packet["form"] != packet.get("invoice"):
        return "stop: reconcile material"
    state = {"snapshot": packet, "ticket": ticket, "status": "pending",
             "request_key": str(uuid4()),
             "source": str(folder / "current.json")}
    await store.create_session(**address(ticket), state=state)
    await run_part(store, ticket, types.Part(text="review"))
    session = await store.get_session(**address(ticket))
    call, = requests(session)
    reply = dict(case=code, ticket=ticket, call=call.id,
                 actor="reviewer", decision="accept")
    template = json.dumps(reply, indent=2) + "\n"
    (folder / "ticket.json").write_text(template)
    answer_path = folder / "answer.json"
    if not answer_path.exists():
        answer_path.write_text(template)
    return f"opened {ticket}"


async def answer(store, folder, code, states):
    path = folder / "answer.json"
    if not path.exists():
        return "stop: no answer file"
    reply = read(path)
    ticket = reply.get("ticket")
    state = states.get(ticket)
    if not state or reply.get("case") != code:
        return "stop: unknown case or ticket"
    if state["snapshot"]["case"] != code:
        return "stop: unknown case or ticket"
    if state["status"] != "pending":
        return "stop: already answered"
    pending = [s for s in states.values()
               if s["snapshot"]["case"] == code and s["status"] == "pending"]
    if len(pending) != 1:
        return "stop: ambiguous pending tickets"
    if reply.get("actor") != "reviewer":
        return "stop: forbidden"
    if reply.get("decision") not in {"accept", "hold"}:
        return "stop: unknown decision"
    session = await store.get_session(**address(ticket))
    calls = requests(session)
    if len(calls) != 1 or calls[0].id != reply.get("call"):
        return "stop: unmatched call"
    await run_part(store, ticket, response(calls[0], reply["decision"]))
    return f"answered {ticket} by reviewer"


async def operate(code, folder, action):
    packet = read(folder / "current.json")
    store = SqliteSessionService(db_path=str(folder / "sessions.db"))
    try:
        states = await index(store)
        if packet.get("case") != code:
            message = "stop: wrong case"
        elif type(packet.get("revision")) is not int or packet["revision"] < 1:
            message = "stop: invalid revision"
        elif action == "start":
            message = await start(store, folder, packet, states)
        elif action == "answer":
            message = await answer(store, folder, code, states)
        elif action == "run":
            message = "inspection only"
        else:
            message = "stop: unknown action"
        return [f'current {code} revision={packet["revision"]}', message,
                *summary(await index(store))]
    finally:
        await store.close()
