"""Compare an appointment observation with the amended booking.
Book: Chapter 3, section 3.4
Run: python ch03/solutions/booking.py
"""
from google.adk.sessions import InMemorySessionService

import asyncio
import runpy
from pathlib import Path

start = runpy.run_path(str(Path(__file__).resolve().parents[1] / "start.py"))
address, recall, observe = start["address"], start["recall"], start["observe"]


async def booking():
    service = InMemorySessionService()
    key = address("ada", "appointment")
    await service.create_session(**key)
    bookings = {"B4": "09:00"}
    await observe(service, key, bookings, "B4", "turn1")
    bookings["B4"] = "10:00"
    previous = await recall(service, key)
    current = await observe(service, key, bookings, "B4", "turn2")
    return previous, current


if __name__ == "__main__":
    print(*asyncio.run(booking()), sep="\n")
