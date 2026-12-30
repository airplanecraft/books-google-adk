"""Record a refusal while a second request remains open.
Book: Chapter 10, section 10.4
Run: python ch10/solutions/refusal.py
"""
import asyncio

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from review import Desk


# region: script
FIRST_CHOICE = "hold"
SECOND_CHOICE = None


async def round_trip(code, first_choice, second_choice):
    desk = Desk()
    other = "P7" if code == "P8" else "P8"
    try:
        rows = []
        conflict = await desk.open(code, 1, "A", "B")
        rows.append(f"{code} r1 {conflict}")
        for case in (code, other):
            status = await desk.open(case, 2, "A", "A")
            call = await desk.call(case)
            rows.append(f"{case} r2 {status} {call.name} {call.id}")
        first = await desk.call(code)
        second = await desk.call(other)
        bad_case = await desk.reply(code, other, first.id, "accept")
        bad_call = await desk.reply(code, code, second.id, "accept")
        rows.extend([f"case check: {bad_case}", f"ID check: {bad_call}"])
        for case, call, choice in ((code, first, first_choice),
                                   (other, second, second_choice)):
            if choice is not None:
                outcome = await desk.reply(case, case, call.id, choice)
                rows.append(f"{case} reply {choice}: {outcome}")
            rows.append(f"{case} state {await desk.status(case)}")
        if first_choice in {"accept", "hold"}:
            replay = await desk.reply(code, code, first.id, first_choice)
            rows.append(f"{code} replay: {replay}")
        return rows
    finally:
        await desk.runner.close()
# endregion


def execute(code: str) -> list[str]:
    return asyncio.run(round_trip(code, FIRST_CHOICE, SECOND_CHOICE))


if __name__ == "__main__":
    print(*execute("P7"), sep="\n")
