"""Check whether a second request can inherit the first request's reads.
Book: Chapter 15, section 15.4
Run: python ch15/solutions/identity.py
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import shutil


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder) / "code"
        shutil.copytree(Path(__file__).resolve().parents[2], root,
                        ignore=shutil.ignore_patterns("work", ".venv", "__pycache__"))

        def lab(*args):
            return subprocess.check_output([sys.executable, "lab.py", *args], cwd=root, text=True)

        lab("start", "15", "--work", "newrequest")
        args = ("run", "newrequest", "--action", "recover")
        first = lab(*args)
        same = lab(*args)
        assert "A reused 12" in same
        path = root / "work/newrequest/settings.json"
        settings = json.loads(path.read_text())
        settings["request"] = "R2"
        path.write_text(json.dumps(settings))
        different = lab(*args)
        lab("check", "newrequest")
        assert "reused" not in different and "B read 1 completed" in different
        print(first, same, different, sep="")
