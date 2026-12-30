"""Check recorded rows against the stored review and its source.
Book: Chapter 11, section 11.4
Run: python lab.py check try11
"""
import asyncio
import json

from google.adk.sessions.sqlite_session_service import SqliteSessionService

from engine import index


async def inspect(folder):
    store = SqliteSessionService(db_path=str(folder / "sessions.db"))
    try:
        return await index(store)
    finally:
        await store.close()


def message_matches(message, states):
    if message == "inspection only":
        return True
    if message.startswith("opened "):
        ticket = message.removeprefix("opened ")
        return states.get(ticket, {}).get("status") == "pending"
    if message.startswith("answered "):
        for ticket, state in states.items():
            if message == f"answered {ticket} by reviewer":
                return state["status"] in {"ready", "hold", "stale"}
        return False
    stops = {
        "stop: inspect existing ticket", "stop: revision must advance",
        "stop: reconcile material", "stop: no answer file",
        "stop: unknown case or ticket", "stop: already answered",
        "stop: ambiguous pending tickets", "stop: forbidden",
        "stop: unknown decision", "stop: unmatched call",
        "stop: invalid revision", "stop: unknown action",
    }
    return message in stops


def verify_workspace(code, rows, folder):
    packet = json.loads((folder / "current.json").read_text())
    if not (folder / "sessions.db").exists() or len(rows) < 3:
        return False
    heading = f'current {code} revision={packet["revision"]}'
    if packet["case"] != code or rows[0] != heading:
        return False
    expected = []
    states = asyncio.run(inspect(folder))
    if not message_matches(rows[1], states):
        return False
    for key, state in states.items():
        snap = state["snapshot"]
        rev = snap["revision"]
        status = state["status"]
        decision = state.get("decision", "-")
        checked = state.get("checked", "-")
        expected.append(f"index {key} {status} submitted={rev} "
                        f"checked={checked} decision={decision}")
        if status == "ready":
            handoff = state.get("handoff")
            if decision != "accept" or rev != checked:
                return False
            if handoff != [snap["case"], rev]:
                return False
            expected.append(f'handoff {snap["case"]} revision={rev}')
        elif "handoff" in state or status not in {"pending", "stale", "hold"}:
            return False
        elif status == "hold" and (decision != "hold" or checked != rev):
            return False
    return rows[2:] == (expected or ["index empty"])
