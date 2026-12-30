"""Route a second case's answer while preserving the first open call.
Book: Chapter 10, section 10.3
Run: python ch10/solutions/pairs.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from review import Desk


async def pairs():
    desk = Desk()
    try:
        for case in ("P31", "P41"):
            await desk.open(case, 4, "C", "C")
        letter = await desk.call("P41")
        outcome = await desk.reply("P31", "P41", letter.id, "accept")
        assert outcome == "wrong case"
        print("P31 delivery:", outcome)
        print("P41 delivery:", await desk.reply("P41", "P41", letter.id, "accept"))
        print("P31 state", await desk.status("P31"))
    finally:
        await desk.runner.close()


if __name__ == "__main__":
    asyncio.run(pairs())
