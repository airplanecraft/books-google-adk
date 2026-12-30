"""Compare three responses from the third required source.
Book: Chapter 11, section 11.4
Run: python ch11/solutions/three_runs.py
"""
import contextlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

from third import add

lesson = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(lesson))
from start import execute

with tempfile.TemporaryDirectory() as temp, contextlib.chdir(temp):
    fixture = Path("slips.json")
    shutil.copy(lesson / fixture, fixture)
    for count, label in [(12, "C"), (12, "B"), (0, "C")]:
        add(Path.cwd(), count)
        packet = json.loads(fixture.read_text())
        packet["reads"]["C"]["source"] = label
        fixture.write_text(json.dumps(packet))
        rows = execute("baseline")
        print(rows[2], "|", rows[-1])
