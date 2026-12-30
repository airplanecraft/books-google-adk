"""Compare memory with a durable review workspace.
Book: Chapter 11, section 11.1
Run: python lab.py demo try11
"""
import asyncio
from pathlib import Path
import subprocess
import sys

from desk import operate
import memory_probe


def memory_demo() -> list[str]:
    rows = []
    for label in ["first", "second"]:
        result = subprocess.check_output(
            [sys.executable, memory_probe.__file__, label], text=True,
        )
        rows.append(f"{label} process: {result.strip()}")
    return rows


def execute(code: str, folder: Path, action: str) -> list[str]:
    if action == "demo":
        return memory_demo()
    return asyncio.run(operate(code, folder, action))
