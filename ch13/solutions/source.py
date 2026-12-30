"""Compare two independent review cases.
Book: Chapter 13, section 13.4
Run: python ch13/solutions/source.py
"""
import asyncio
import json
import sys
from pathlib import Path

lesson = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(lesson))
from reviewer import run

packet = json.loads((lesson / "packet.json").read_text())
packet.update(case="D8", source="dispatch")
for action in ['wrong-case', 'wrong-id']:
    print(action)
    print(*asyncio.run(run(action, packet)), sep="\n")
