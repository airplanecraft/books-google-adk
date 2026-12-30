"""Resume a review from a previous process.
Book: Chapter 14, section 14.2
Run: python lab.py run try14
"""
import asyncio
from review import step


def execute(action: str) -> list[str]:
    return asyncio.run(step(action))
