"""Observe and answer one ADK interruption.
Book: Chapter 13, section 13.2
Run: python lab.py run try13
"""
from google.adk import Context, Event, Runner, Workflow
from google.adk.events import RequestInput
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import node
from google.genai import types


# region: pause
@node(rerun_on_resume=True)
async def review(ctx: Context):
    key = "review-slip"
    if key not in ctx.resume_inputs:
        yield RequestInput(interrupt_id=key,
                           message="Accept or refuse this filing?")
        return
    choice = ctx.resume_inputs[key]
    if isinstance(choice, dict):
        choice = choice.get("result")
    status = {"accept": "ready", "refuse": "refused"}[choice]
    yield Event(state={"decision": status}, message=status)
# endregion


async def submit(runner, sid, part):
    message = types.Content(role="user", parts=[part])
    async for _ in runner.run_async(user_id="reader", session_id=sid,
                                    new_message=message):
        pass


async def open_review(store, runner, sid, packet):
    ident = dict(app_name="desk", user_id="reader", session_id=sid)
    await store.create_session(**ident, state={"submitted": packet})
    await submit(runner, sid, types.Part(text="review"))
    session = await store.get_session(**ident)
    calls = [c for e in session.events for c in e.get_function_calls()
             if c.name == "adk_request_input"]
    call, = calls
    return ident, call


# region: compare
def preflight(ticket, reply, current, decision):
    if decision:
        return "already decided"
    if reply is None:
        return "no reply"
    for field in ("session", "case", "source", "revision", "id", "name"):
        if reply.get(field) != ticket[field]:
            return f"wrong {field}"
    if current != ticket["revision"]:
        return "revision changed"
    if reply.get("choice") not in ("accept", "refuse"):
        return "unknown choice"
    return "deliver"
# endregion


async def run(action, packet):
    store = InMemorySessionService()
    runner = Runner(app_name="desk", session_service=store,
                    node=Workflow(name="desk", edges=[("START", review)]))
    try:
        ident, call = await open_review(store, runner, "first", packet)
        ticket = {k: packet[k] for k in ("case", "source", "revision")}
        ticket.update(session=ident["session_id"], id=call.id, name=call.name)
        reply = dict(ticket, choice="accept")
        current = packet["revision"]
        rows = [f"{packet['case']} {packet['source']} r{current}: {packet['body']}",
                f"pending call: {call.name} | id present: {bool(call.id)}"]
        if action == "other-call":
            other_ident, other = await open_review(store, runner, "second", packet)
            reply.update(session=other_ident["session_id"], id=other.id, name=other.name)
            rows.append(f"second session, same call id: {other.id == call.id}")
        elif action == "wrong-id":
            reply["id"] += "-other"
        elif action == "wrong-source":
            reply["source"] = "office" if packet["source"] != "office" else "device"
        elif action == "wrong-case":
            reply["case"] += "-other"
        elif action == "wrong-name":
            reply["name"] = "other_review"
        elif action == "stale":
            current += 1
        elif action == "silent":
            reply = None
        elif action == "refuse":
            reply["choice"] = "refuse"
        elif action == "unknown":
            reply["choice"] = "maybe"
        elif action not in ("baseline", "demo", "duplicate"):
            raise ValueError("Unknown action")
        delivered = 0
        for _ in range(2 if action == "duplicate" else 1):
            saved = await store.get_session(**ident)
            gate = preflight(ticket, reply, current, saved.state.get("decision"))
            rows.append(f"preflight: {gate}")
            if gate == "deliver":
                # region: answer
                response = types.FunctionResponse(
                    id=reply["id"], name=reply["name"],
                    response={"result": reply["choice"]})
                await submit(runner, ident["session_id"],
                             types.Part(function_response=response))
                # endregion
                delivered += 1
        saved = await store.get_session(**ident)
        rows.append(f"responses sent: {delivered}")
        rows.append("case status: " + saved.state.get("decision", "pending"))
        return rows
    finally:
        await runner.close()
