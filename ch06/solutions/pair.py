"""Compare an absent packet under two selections.
Book: Chapter 6, section 6.4
Run: python ch06/solutions/pair.py
"""
import asyncio
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from start import observe

for selected in ("P7", "P8"):
    rows = asyncio.run(observe(selected, "P8"))
    print(*rows, sep="\n")
print("Neither response supplies a quantity.")
