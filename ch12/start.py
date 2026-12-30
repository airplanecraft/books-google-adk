"""Recover a packet after its invoice branch stops responding.
Book: Chapter 12, section 12.1
Run: python lab.py run try12 --code P7
"""
import asyncio

from runner import run_local


async def read(code, revision, source, blocked=False):
    if blocked:
        await asyncio.Event().wait()
    if code == "P9" and source == "invoice":
        return "missing"
    return "B" if revision == 1 and source == "invoice" else "A"


# region: bounded
async def attempt(code, revision, source, number, blocked, log):
    try:
        async with asyncio.timeout(0.01):
            value = await read(code, revision, source, blocked)
    except TimeoutError:
        value = "timeout"
    log.append(f"r{revision} {source} attempt={number} {value}")
    return value
# endregion


# region: stop
async def stop_probe():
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
        return "probe cancelled"
    return "probe completed"
# endregion


# region: select
def plan(previous, current, rows):
    sources = ("form", "invoice")
    if previous != current:
        return {}, sources
    kept = {key: value for key, value in rows.items() if value != "timeout"}
    return kept, [source for source in sources if source not in kept]
# endregion


async def recover(code):
    log = [f"case {code}"]
    sources = ("form", "invoice")
    results = await asyncio.gather(
        attempt(code, 1, "form", 1, False, log),
        attempt(code, 1, "invoice", 1, True, log),
    )
    original = dict(zip(sources, results))
    log.append(await stop_probe())
    revision = 2 if code == "P8" else 1
    rows, wanted = plan(1, revision, original)
    log.append(f"r{revision} reuse={','.join(rows) or 'none'}")
    for source in wanted:
        number = 2 if revision == 1 else 1
        rows[source] = await attempt(
            code, revision, source, number, code == "P10", log
        )
    if "timeout" in rows.values():
        route = "fault"
    elif "missing" in rows.values():
        route = "incomplete"
    elif rows["form"] != rows["invoice"]:
        route = "review"
    else:
        route = "await_signature"
    return [*log, f"r{revision} route={route}"]


def execute(code: str) -> list[str]:
    return asyncio.run(run_local(recover, code))
