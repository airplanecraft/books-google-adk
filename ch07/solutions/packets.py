"""Compare two revised fixtures in isolation.
Book: Chapter 7, section 7.4
Run: python ch07/solutions/packets.py
"""
import json
import os
from pathlib import Path
import sys
import tempfile

lesson = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(lesson))
from start import inspect_claims

with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)
    slips = json.loads((lesson / "slips.json").read_text())
    for revision, packet in [(10, "P7"), (11, "P8")]:
        slips[1]["revision"] = revision
        slips[1]["text"] = f"{packet} slip B: 12 units"
        Path("slips.json").write_text(json.dumps(slips))
        print(*inspect_claims("baseline"), sep="\n")
