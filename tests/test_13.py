"""Exercise Chapter 13 with real ADK sessions.
Book: Chapter 13, section 13.4
Run: python tests/test_13.py
"""
import asyncio
import json
import subprocess
import sys
from pathlib import Path

lesson = Path(__file__).resolve().parents[1] / "ch13"
sys.path.insert(0, str(lesson))
from reviewer import run
from verify import verify

packet = json.loads((lesson / "packet.json").read_text())
for action in ("baseline", "other-call", "wrong-id", "wrong-case", "wrong-name",
               "stale", "wrong-source", "unknown", "duplicate", "refuse", "silent"):
    rows = asyncio.run(run(action, packet))
    assert verify(action, rows, lesson), (action, rows)
    assert not verify(action, rows[:-1], lesson)
    assert not verify(action, rows + ["case status: ready"], lesson)
print("11 review paths verified")

for path, filing, gates, sends in (
    ("ch13/solutions/source.py", "D8 dispatch r7: approved",
     ["wrong case", "wrong id"], [0, 0]),
    ("ch13/solutions/choice.py", "A9 device r31: refused",
     ["unknown choice", "revision changed", "deliver"], [0, 0, 1]),
):
    output = subprocess.check_output([sys.executable, path], cwd=lesson.parent, text=True)
    lines = output.splitlines()
    assert lines.count(filing) == len(gates)
    assert [line for line in lines if line.startswith("preflight:")] == [
        "preflight: " + gate for gate in gates]
    assert [line for line in lines if line.startswith("responses sent:")] == [
        f"responses sent: {count}" for count in sends]

office = {**packet, "source": "office"}
rows = asyncio.run(run("wrong-source", office))
assert "preflight: wrong source" in rows and "responses sent: 0" in rows, rows
