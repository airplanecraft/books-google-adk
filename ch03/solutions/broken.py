"""Compare a packet's last observed status with its current record.
Book: Chapter 3, section 3.1
Run: python lab.py run try03 --code P7
"""
import asyncio

from google.adk.events import Event, EventActions
from google.adk.sessions import InMemorySessionService


# region: address
def address(user, name):
    return dict(app_name="intake", user_id=user, session_id=name)


async def recall(service, key):
    session = await service.get_session(**key)
    return session.state.get("last_seen", "empty")
# endregion


# region: observe
async def observe(service, key, registry, code, turn):
    status = registry.get(code, "missing")
    observation = f"{code} {status}"
    event = Event(
        author="desk",
        invocation_id=turn,
        actions=EventActions(state_delta={"last_seen": observation}),
    )
    session = await service.get_session(**key)
    await service.append_event(session=session, event=event)
    return observation
# endregion


async def compare(code):
    # region: create
    service = InMemorySessionService()
    first = address("ada", "morning")
    second = address("ada", "afternoon")
    other = address("ben", "morning")
    for key in (first, second, other):
        await service.create_session(**key)
    # endregion
    registry = {"P7": "filed", "P12": "filed"}
    result = await observe(service, first, registry, code, "turn1")
    rows = [f"turn 1 lookup: {result}"]
    rows.append(f"turn 2 recall: {await recall(service, first)}")
    rows.append(f"new session: {await recall(service, second)}")
    rows.append(f"other user: {await recall(service, first)}")
    # region: refresh
    registry[code] = "revised"
    rows.append(f"source now: {code} {registry[code]}")
    rows.append(f"before lookup: {await recall(service, first)}")
    await observe(service, first, registry, code, "turn3")
    rows.append(f"after lookup: {await recall(service, first)}")
    # endregion
    return rows


def execute(code: str) -> list[str]:
    return asyncio.run(compare(code))
