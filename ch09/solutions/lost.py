"""Reproduce a merge that discards earlier arrivals.
Book: Chapter 9, section 9.1
Run: python ch09/solutions/lost.py
"""
import asyncio
import json

from google.adk import Context, Event, Runner, Workflow
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import node
from google.genai import types


def packet(code, mode):
    revision = 2 if code in {"P9", "P11"} else 1
    slow_index = 0 if mode == "reverse" else 1
    items = []
    for index, source in enumerate(("form", "invoice")):
        value = "B" if index and revision == 1 else "A"
        if index and code == "P8":
            source, value = "form", "A"
        rev = 1 if index and code == "P9" else revision
        items.append(dict(case=code, source=source, revision=rev,
                          raw=f"device={value}", value=value,
                          failed=bool(index and code == "P10"),
                          delay=.15 if index == slow_index else 0))
    return dict(case=code, revision=revision, items=items, mode=mode)


@node
async def read_source(node_input: dict):
    row = dict(node_input)
    await asyncio.sleep(row.pop("delay"))
    if row["failed"]:
        row.update(raw="", value=None)
    return row


# region: merge
def merge(rows, case, revision):
    current = [r for r in rows if r["case"] == case
               and r["revision"] == revision]
    if any(r["failed"] for r in current):
        return "fault"
    if sorted(r["source"] for r in current) != ["form", "invoice"]:
        return "incomplete"
    if len({r["value"] for r in current}) > 1:
        return "review"
    return "await_signature"
# endregion


# region: parent
@node(rerun_on_resume=True)
async def collect(ctx: Context, node_input: str):
    request = json.loads(node_input)
    calls = [ctx.run_node(read_source, node_input=item,
                          use_sub_branch=True)
             for item in request["items"]]
    if request["mode"] == "serial":
        rows = [await call for call in calls]
    else:
        rows = [await call for call in asyncio.as_completed(calls)]
    route = merge(rows[-1:], request["case"], request["revision"])
    yield Event(state={"rows": rows, "route": route}, message=route)
# endregion


async def compare(code):
    service = InMemorySessionService()
    workflow = Workflow(name="intake", edges=[("START", collect)])
    runner = Runner(node=workflow, app_name="intake", session_service=service)
    report = []
    try:
        for mode in ("serial", "forward", "reverse"):
            data = packet(code, mode)
            session = await service.create_session(app_name="intake", user_id="lab")
            address = dict(user_id="lab", session_id=session.id)
            message = types.Content(role="user", parts=[
                types.Part(text=json.dumps(data))])
            async for _ in runner.run_async(**address, new_message=message):
                pass
            result = await service.get_session(app_name="intake", **address)
            rows = result.state["rows"]
            labels = [f"{r['source']}@{r['revision']}="
                      f"{'fault' if r['failed'] else r['value']}" for r in rows]
            report.append(f"{mode} {code} r{data['revision']} " +
                          " ".join(labels) + f" route={result.state['route']}")
    finally:
        await runner.close()
    return report


def execute(code: str) -> list[str]:
    return asyncio.run(compare(code))


if __name__ == "__main__":
    print(*execute("P7"), sep="\n")
