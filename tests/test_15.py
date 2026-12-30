"""Run both chapter exercises without a model.
Book: Chapter 15, section 15.4
Run: python tests/test_15.py
"""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
for name in ("ch15/solutions/limit.py", "ch15/solutions/identity.py"):
    subprocess.run([sys.executable, name], cwd=root, check=True)

# Both plausible wrong results must fail, even with internally consistent counts.
import json
import runpy
import tempfile

verify = runpy.run_path(str(root / "ch15/verify.py"))["verify"]
with tempfile.TemporaryDirectory() as temp:
    folder = Path(temp)
    settings = dict(request="R2", packet="P7", revision=2, limit=1)
    (folder / "settings.json").write_text(json.dumps(settings))
    def records(request):
        return {slot: dict(identity=[request, "P7", 2, slot], status="completed", count=12)
                for slot in ("A", "B")}
    (folder / "before.json").write_text(json.dumps(records("R1")))
    (folder / "reads.json").write_text(json.dumps(records("R2")))
    header = ["R2 P7 revision 2"]
    tail = ["A status completed", "B status completed"]
    assert not verify("recover", header + ["A reused 12", "B reused 12"] + tail, folder)
    extra = ["A read 1 completed 12", "B read 1 timeout", "B read 2 completed 12"]
    assert not verify("transient", header + extra + tail, folder)
    print("Rejected cross-request reuse and an extra attempt.")
