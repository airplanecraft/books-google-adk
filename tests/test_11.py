"""Exercise routing boundaries against known dispositions and independent checks.
Book: Chapter 11, section 11.4
Run: python tests/test_11.py
"""
import contextlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

lesson = Path(__file__).resolve().parents[1] / "ch11"
sys.path.insert(0, str(lesson))
from start import execute
from verify import verify
from solutions.coverage import candidates

with tempfile.TemporaryDirectory() as directory, contextlib.chdir(directory):
    fixture = Path("slips.json")
    shutil.copy(lesson / fixture, fixture)
    cases = {"baseline":"ready","absent":"request_evidence","conflict":"conflict",
             "fault":"investigate","swapped":"investigate","mixed":"investigate"}
    for action, outcome in cases.items():
        rows = execute(action)
        assert rows[-2:] == ["route " + outcome, "end " + outcome]
        assert verify(action, rows, Path.cwd())
        assert not verify(action, rows[:-1], Path.cwd())
        assert not verify(action, [*rows[:-1], "end wrong"], Path.cwd())
    original = fixture.read_text()
    missing = json.loads(original)
    del missing["reads"]["B"]
    fixture.write_text(json.dumps(missing))
    rows = execute("baseline")
    assert rows[1] == "B@9 fault:no-response"
    assert rows[-1] == "end investigate"
    assert verify("baseline", rows, Path.cwd())
    for field, bad in (("units", True), ("units", "12"), ("revision", 4),
                       ("packet", "P8"), ("source", "A")):
        packet = json.loads(original)
        packet["reads"]["B"][field] = bad
        fixture.write_text(json.dumps(packet))
        rows = execute("baseline")
        assert rows[-1] == "end investigate"
        assert verify("baseline", rows, Path.cwd())
for state in ("equal","different","absent","fault"):
    assert len(candidates(state, "fixed")) == 1
assert candidates("fault","gap") == []
assert candidates("different","broad-first")[0] != candidates("different","broad-last")[0]
print("Chapter 11 route, rejection and coverage checks passed")

from subprocess import check_output

kit = lesson.parent
with tempfile.TemporaryDirectory() as directory:
    folder = Path(directory)
    shutil.copy(lesson / "slips.json", folder)
    check_output([sys.executable, "ch11/solutions/third.py", directory, "0"], cwd=kit)
    with contextlib.chdir(folder):
        assert execute("baseline")[-1] == "end conflict"
assert "fault matches=none" in check_output(
    [sys.executable, "ch11/solutions/coverage.py", "gap"], cwd=kit, text=True)

assert check_output([sys.executable, "ch11/solutions/three_runs.py"], cwd=kit, text=True).splitlines() == [
    "C@2 valid units=12 | end ready", "C@2 fault:source | end investigate",
    "C@2 valid units=0 | end conflict"]
table = check_output([sys.executable, "ch11/solutions/equal_overlap.py"], cwd=kit, text=True).splitlines()
assert table[0] == "widened equal ready,conflict first=ready"
for line, desk in zip(table[4:], ["ready","conflict","request_evidence","investigate"], strict=True):
    assert line.split()[2:] == [desk, "first=" + desk]
