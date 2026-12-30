"""Read review records and run the approval node.
Book: Chapter 14, section 14.2
Run: python lab.py run try14 --action start
"""
import hashlib
import json
from pathlib import Path

from google.adk import Context, Event
from google.adk.events import RequestInput
from google.adk.workflow import node
from google.genai import types


def load(path):
    return json.loads(Path(path).read_text())


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identity(case):
    return dict(app_name="desk", user_id="reader", session_id=case)


# region: pause
@node(rerun_on_resume=True)
async def review(ctx: Context):
    revision = ctx.state["submitted"]
    key = f"packet-{revision}"
    if key not in ctx.resume_inputs:
        yield RequestInput(interrupt_id=key,
                           message=f"Review revision {revision}")
        return
    current = load("current.json")
    status = "ready" if current == revision else "stale"
    yield Event(state={"status": status, "checked": current}, message=status)
# endregion


def calls(session):
    return [c for event in session.events for c in event.get_function_calls()
            if c.name == "adk_request_input"]


async def submit(runner, case, part):
    message = types.Content(role="user", parts=[part])
    async for _ in runner.run_async(user_id="reader", session_id=case,
                                    new_message=message):
        pass


# region: evidence
def evidence(ref):
    path = Path("evidence") / f'v{ref["version"]}.txt'
    if not path.is_file():
        return "missing"
    if digest(path) != ref["digest"]:
        return "changed"
    return "verified"
# endregion


