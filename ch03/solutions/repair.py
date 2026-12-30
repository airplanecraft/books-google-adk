"""Retrieve the afternoon session’s observation.
Book: Chapter 3, section 3.3
Run: python ch03/solutions/repair.py
"""
import asyncio
import runpy
from pathlib import Path

start = runpy.run_path(str(Path(__file__).resolve().parents[1] / "start.py"))
address, recall, observe = start["address"], start["recall"], start["observe"]


async def afternoon_row(service):
    value = await recall(service, address("ada", "afternoon"))
    return f"new session: {value}"


async def example():
    from google.adk.sessions import InMemorySessionService
    service = InMemorySessionService()
    ada = address("ada", "morning")
    await service.create_session(**ada)
    await service.create_session(**address("ada", "afternoon"))
    await observe(service, ada, {"P12": "filed"}, "P12", "turn1")
    print(await afternoon_row(service))


if __name__ == "__main__":
    asyncio.run(example())
