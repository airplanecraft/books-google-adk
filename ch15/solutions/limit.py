"""Compare a transient failure under two attempt budgets.
Book: Chapter 15, section 15.2
Run: python ch15/solutions/limit.py
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import shutil


def run_case(root, name, limit):
    def lab(*args):
        return subprocess.check_output([sys.executable, "lab.py", *args], cwd=root, text=True)
    lab("start", "15", "--work", name)
    path = root / "work" / name / "settings.json"
    data = json.loads(path.read_text())
    data["limit"] = limit
    path.write_text(json.dumps(data))
    result = lab("run", name, "--action", "transient")
    print(result, end="")
    lab("check", name)
    return result


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder) / "code"
        shutil.copytree(Path(__file__).resolve().parents[2], root,
                        ignore=shutil.ignore_patterns("work", ".venv", "__pycache__"))
        assert "B status unknown" in run_case(root, "one", 1)
        assert "B read 2 completed 12" in run_case(root, "two", 2)
