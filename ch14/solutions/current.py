"""Test an immediate reply in a fresh workspace.
Book: Chapter 14, section 14.4
Run: python ch14/solutions/current.py
"""
from pathlib import Path
import subprocess
import sys
import tempfile
import shutil
import json

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "code"
    shutil.copytree(Path(__file__).resolve().parents[2], root,
                    ignore=shutil.ignore_patterns("work", ".venv", "__pycache__"))
    def run(*args):
        output = subprocess.check_output([sys.executable, "lab.py", *args], cwd=root, text=True)
        print(output, end="", flush=True)
        return output

    run("start", "14", "--work", "try14")
    run("run", "try14", "--action", "start")
    path = root / "work/try14/reply-case-7.json"
    original = path.read_bytes()
    reply = json.loads(original)
    reply["id"] += "-other"
    path.write_text(json.dumps(reply))
    assert "case-7: pending, reply mismatch" in run("run", "try14", "--action", "answer")
    run("check", "try14")
    subprocess.run([sys.executable, "ch14/observe.py", "work/try14", "case-7"],
                   cwd=root, check=True)
    path.write_bytes(original)
    assert "case-7: ready" in run("run", "try14", "--action", "answer")
    run("check", "try14")
    subprocess.run([sys.executable, "ch14/observe.py", "work/try14", "case-7"],
                   cwd=root, check=True)
