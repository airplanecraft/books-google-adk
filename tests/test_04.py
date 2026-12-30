"""Check chapter 4 from the command line.
Book: Chapter 4, section 4.4
Run: python tests/test_04.py
"""
from pathlib import Path
import runpy
import subprocess
import sys

code = Path(__file__).resolve().parents[1]
lesson = code / "ch04"
execute = runpy.run_path(str(lesson / "start.py"))["execute"]
verify = runpy.run_path(str(lesson / "verify.py"))["verify"]
for action in ("baseline", "revise", "history", "fresh", "transfer", "isolate"):
    rows = execute(action)
    assert verify(action, rows, None)
    assert not verify(action, rows[:-1], None)
assert not verify("fresh", execute("history"), None)
assert not verify("revise", execute("baseline"), None)
for name, expected in [("ch04/solutions/request.py", "transfer | instruction Record the packet. | user Inspect P12 | reply Received."),
                       ("ch04/solutions/sessions.py", "isolate earlier packet visible: False")]:
    out = subprocess.check_output([sys.executable, code / name], text=True)
    assert expected in out.splitlines()
print("Chapter 4 checks passed")
