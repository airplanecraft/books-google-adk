"""Create or seek a session in one process's memory.
Book: Chapter 11, section 11.1
Run: python ch11/memory_probe.py first
"""
import asyncio
import sys

from google.adk.sessions import InMemorySessionService


# region: process
async def observe(label: str) -> str:
    store = InMemorySessionService()
    key = dict(app_name="desk", user_id="local", session_id="P7-r2")
    if label == "first":
        await store.create_session(**key)
    found = await store.get_session(**key)
    return "found" if found else "missing"
# endregion


if __name__ == "__main__":
    print(asyncio.run(observe(sys.argv[1])))
