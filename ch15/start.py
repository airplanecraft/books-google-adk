"""Recover a partially read packet in a local ADK workflow.
Book: Chapter 15, section 15.1
Run: python lab.py run try15
"""
import asyncio
import json
from pathlib import Path
from google.adk import Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.genai import types

# region: timeout
async def bounded_read(blocked, seconds):
    async def source():
        if blocked:
            await asyncio.Event().wait()
        return 12
    return await asyncio.wait_for(source(), timeout=seconds)
# endregion


async def inspect(action):
    settings = json.loads(Path("settings.json").read_text())
    limit = settings["limit"]
    if type(limit) is not int or not 1 <= limit <= 4:
        raise ValueError("Choose an attempt limit from 1 through 4.")
    identity = [settings[k] for k in ("request", "packet", "revision")]
    cache = Path("reads.json")
    saved = json.loads(cache.read_text()) if cache.exists() else {}
    Path("before.json").write_text(json.dumps(saved))
    rows = []

    async def check():
        for slot in ("A", "B"):
            record = saved.get(slot, {})
            # region: reuse
            if (record.get("identity") == identity + [slot]
                    and record.get("status") == "completed"):
                rows.append(f"{slot} reused {record['count']}")
                continue
            # endregion
            record = {"identity": identity + [slot], "status": "unknown"}
            saved[slot] = record
            if action == "cancel" and slot == "B":
                entered = asyncio.Event()

                async def pending():
                    entered.set()
                    await asyncio.Event().wait()

                task = asyncio.create_task(pending())
                await entered.wait()
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    record["status"] = "cancelled"
                    rows.append("B local task cancelled")
            else:
                # region: retry
                for attempt in range(1, limit + 1):
                    blocked = slot == "B" and (
                        action in {"baseline", "demo"}
                        or (action == "transient" and attempt == 1))
                    try:
                        count = await bounded_read(
                            blocked, seconds=settings["seconds"])
                    except TimeoutError:
                        rows.append(f"{slot} read {attempt} timeout")
                        continue
                    record.update(status="completed", count=count)
                    rows.append(f"{slot} read {attempt} completed {count}")
                    break
                # endregion
            temp = cache.with_suffix(".tmp")
            temp.write_text(json.dumps(saved))
            temp.replace(cache)
        for slot in ("A", "B"):
            rows.append(f"{slot} status {saved[slot]['status']}")
        for line in rows:
            yield Event(message=line)

    sessions = InMemorySessionService()
    runner = Runner(node=Workflow(name="recovery", edges=[("START", check)]),
                    app_name="lab", session_service=sessions)
    try:
        session = await sessions.create_session(app_name="lab", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=action)])
        result = [" ".join(map(str, identity[:2])) + f" revision {identity[2]}"]
        async for event in runner.run_async(user_id="reader", session_id=session.id,
                                            new_message=message):
            if event.content:
                result.extend(p.text for p in event.content.parts or [] if p.text)
        return result
    finally:
        await runner.close()


def execute(action: str) -> list[str]:
    if action not in {"baseline", "demo", "recover", "transient", "cancel"}:
        raise ValueError("Choose baseline, recover, transient or cancel.")
    return asyncio.run(inspect(action))
