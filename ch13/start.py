"""Run one local review experiment.
Book: Chapter 13, section 13.1
Run: python lab.py run try13
"""
import asyncio
import json
from pathlib import Path
from reviewer import run


def execute(action: str) -> list[str]:
    return asyncio.run(run(action, json.loads(Path("packet.json").read_text())))
