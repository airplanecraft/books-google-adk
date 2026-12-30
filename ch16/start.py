"""Recover a durable receipt after a simulated transport failure.
Book: Chapter 16, section 16.1
Run: python lab.py run try16
"""
import asyncio
import os
import tempfile
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

from google.adk import Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types

from ch16.register import SCHEMA, connect, file_request, revise


# region: transport
def deliver(db, payload, lose_reply=False):
    reply = file_request(db, *payload)
    if lose_reply and reply.startswith("created "):
        raise TimeoutError("reply dropped")
    return reply
# endregion


def schedule(action, path):
    payload = ("R1", "P7", 2, 2)
    rows = ["request R1 packet P7 revision 2 approval 2"]
    with closing(connect(path)) as a, closing(connect(path)) as b:
        a.executescript(SCHEMA)
        if action in ("demo", "baseline", "write-first", "conflict"):
            try:
                deliver(a, payload, lose_reply=True)
            except TimeoutError as error:
                rows.append("A " + str(error))
            if action == "write-first":
                revise(b)
                rows.append("B committed revision 3")
            retry = ("R1", "P7", 2, 1) if action == "conflict" else payload
            rows.append(f"B retry approval {retry[3]} " + deliver(b, retry))
        elif action == "revision-first":
            revise(b)
            rows.append("B committed revision 3")
            rows.append("A reply " + deliver(a, payload))
        elif action in ("busy-commit", "busy-release"):
            b.execute("BEGIN IMMEDIATE")
            rows.append("B holds writer lock")
            rows.append("A first " + deliver(a, payload))
            if action == "busy-commit":
                b.execute("UPDATE authority SET revision=3 WHERE packet='P7'")
                b.commit()
                rows.append("B committed revision 3")
            else:
                b.rollback()
                rows.append("B rolled back")
            rows.append("A retry " + deliver(a, payload))
        else:
            raise ValueError("Unknown action: " + action)
        count, = b.execute("SELECT count(*) FROM filed WHERE request=?", ("R1",)).fetchone()
        rows.append(f"filed R1 rows={count}")
    return rows


def inspect(node_input: str) -> Iterator[Event]:
    with tempfile.TemporaryDirectory(dir=".") as temp:
        path = Path(temp) / "filing.sqlite"
        rows = schedule(node_input, path)
        os.replace(path, "filing.sqlite")
    for row in rows:
        yield Event(message=row)


async def collect(action):
    sessions = InMemorySessionService()
    workflow = Workflow(name="filing", edges=[("START", inspect)])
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
