"""Exercise both solutions, tampered results and the request identity checks.
Book: Chapter 12, section 12.4
Run: python tests/test_12.py
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

source = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    code = Path(temp) / "code"
    shutil.copytree(source, code, ignore=shutil.ignore_patterns("work", "__pycache__"))
    def run(*args, ok=True):
        result = subprocess.run([sys.executable, *args], cwd=code,
                                capture_output=True, text=True, timeout=30)
        assert (result.returncode == 0) == ok, result.stderr
        return result.stdout

    for name in ("third", "absence"):
        run("lab.py", "start", "12", "--work", name)
    out = run("ch12/solutions/third.py", "third")
    assert "finish C\nfinish B\nfinish A" in out and "route conflict" in out
    out = run("ch12/solutions/absence.py", "absence")
    assert all("route " + r in out for r in ("ready", "request_evidence", "investigate"))
    folder = code / "work/absence"
    path = folder / "slips.json"
    original = json.loads(path.read_text())
    for key, value in [("source", "A"), ("packet", "P8"), ("revision", 8)]:
        packet = json.loads(json.dumps(original))
        packet["reads"]["B"][key] = value
        path.write_text(json.dumps(packet))
        out = run("lab.py", "run", "absence", "--action", "reverse")
        assert "B@9 identity-mismatch" in out and "route investigate" in out
        run("lab.py", "check", "absence")
    result = folder / "result.txt"
    saved = json.loads(result.read_text())
    saved["rows"][-1] = "route ready"
    result.write_text(json.dumps(saved))
    run("lab.py", "check", "absence", ok=False)
print("Chapter 12 source identities, exercises and tamper check passed")
