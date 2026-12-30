"""Run the review node and match a response to its open call.
Book: Chapter 10, section 10.2
Run: python lab.py demo try10
"""
from google.adk import Context, Event, Runner, Workflow
from google.adk.events import RequestInput
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import node
from google.genai import types


# region: request
@node(rerun_on_resume=True)
async def review(ctx: Context):
    case = ctx.state["case"]
    revision = ctx.state["revision"]
    key = f"{case}-r{revision}"
    if key not in ctx.resume_inputs:
        yield RequestInput(interrupt_id=key, message=f"Review {case} r{revision}")
        return
    choice = ctx.resume_inputs[key]
    status = "ready" if choice == "accept" else "hold"
    yield Event(state={"status": status}, message=status)
# endregion


class Desk:
    def __init__(self):
        self.store = InMemorySessionService()
        self.runner = Runner(app_name="desk", session_service=self.store,
                             node=Workflow(name="desk", edges=[("START", review)]))

    def address(self, case):
        return dict(app_name="desk", user_id="reader", session_id=case)

    async def send(self, case, part):
        message = types.Content(role="user", parts=[part])
        async for _ in self.runner.run_async(user_id="reader", session_id=case,
                                             new_message=message):
            pass

    async def open(self, case, revision, form, invoice):
        if form != invoice:
            return "conflict"
        await self.store.create_session(**self.address(case),
                                        state={"case": case, "revision": revision})
        await self.send(case, types.Part(text="review"))
        return await self.status(case)

    async def status(self, case):
        session = await self.store.get_session(**self.address(case))
        return session.state.get("status", "pending")

    # region: inspect
    async def call(self, case):
        session = await self.store.get_session(**self.address(case))
        calls = [call for event in session.events
                 for call in event.get_function_calls()
                 if call.name == "adk_request_input"]
        (call,) = calls
        return call
    # endregion

    # region: reply
    async def reply(self, case, reply_case, reply_id, choice):
        if case != reply_case:
            return "wrong case"
        if await self.status(case) != "pending":
            return "already answered"
        call = await self.call(case)
        if call.id != reply_id:
            return "wrong call"
        if choice not in {"accept", "hold"}:
            return "unknown choice"
        response = types.FunctionResponse(
            id=call.id, name=call.name, response={"result": choice})
        await self.send(case, types.Part(function_response=response))
        return await self.status(case)
    # endregion
