"""Run the Chapter 5 fixed model and read its observed events.
Book: Chapter 10, section 10.3
Run: python lab.py run try10 --action compare
"""
import asyncio
import json
import runpy
from pathlib import Path


def current_stock(code):
    script = Path(__file__).with_name("stock_fixture.py")
    events = asyncio.run(runpy.run_path(str(script))["collect"](code))
    call, result, final, _counts = events
    name, _, argument = call.removeprefix("call ").partition(" code=")
    tool, payload = result.removeprefix("result ").split(" ", 1)
    if tool != name:
        raise ValueError("Call and result name different tools.")
    reply = json.dumps(json.loads(payload), sort_keys=True, separators=(",", ":"))
    return f"{name} code={argument}", reply, final.removeprefix("text ")
