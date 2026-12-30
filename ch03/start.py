"""Compare follow-up requests at different conversation addresses.
Book: Chapter 3, section 3.1
Run: python lab.py run try03
"""
import asyncio
from desk import address, create, open_desk, turn


async def compare(action):
    if action not in {"demo", "baseline", "new", "isolate", "restart",
                      "reverse", "alternate"}:
        raise ValueError("Unknown action for chapter 3.")
    service, runner = open_desk()
    rows = []
    first, other = ("second", "reader") if action == "reverse" else ("reader", "second")
    packet = "P12" if action == "alternate" else "P7"
    try:
        await create(service, first, "morning")
        rows += await turn(runner, first, "morning", packet)
        if action == "demo":
            return rows
        saved = await service.get_session(**address(first, "morning"))
        rows.append(f"saved last_seen={saved.state['last_seen']}")
        rows += await turn(runner, first, "morning", "recall")
        if action == "new":
            await create(service, first, "afternoon")
            rows += await turn(runner, first, "afternoon", "recall")
        if action in {"isolate", "reverse"}:
            await create(service, other, "morning")
            rows += await turn(runner, other, "morning", "recall")
            rows += await turn(runner, other, "morning", packet)
            rows += await turn(runner, other, "morning", "P12")
            rows += await turn(runner, first, "morning", "recall")
    finally:
        await runner.close()

    if action == "restart":
        service, runner = open_desk()
        try:
            prior = await service.get_session(**address(first, "morning"))
            rows.append(f"fresh service: session {'absent' if prior is None else 'present'}")
            await create(service, first, "morning")
            rows += await turn(runner, first, "morning", "recall")
            rows += await turn(runner, first, "morning", packet)
        finally:
            await runner.close()
    return rows


def execute(action: str) -> list[str]:
    return asyncio.run(compare(action))
