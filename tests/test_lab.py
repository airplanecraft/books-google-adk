"""Exercise the four reference solutions and check a deliberately wrong result.
Book: Chapter 2, section 2.4
Run: python tests/test_lab.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
for name in ("ch01/solutions/exact.py", "ch01/solutions/library.py",
             "ch02/solutions/repair.py", "ch02/solutions/stock.py"):
    subprocess.run([sys.executable, name], cwd=root, check=True)

with tempfile.TemporaryDirectory() as directory:
    lab = Path(directory) / "lab"
    shutil.copytree(root, lab, ignore=shutil.ignore_patterns(".venv", "work", "__pycache__"))
    for chapter in ("01", "02"):
        def run(*args: str) -> subprocess.CompletedProcess:
            return subprocess.run([sys.executable, "lab.py", *args],
                                  cwd=lab, capture_output=True, text=True)
        assert run("start", chapter, "--work", "case" + chapter).returncode == 0
        assert run("run", "case" + chapter, "--code", "P8").returncode == 0
        assert run("check", "case" + chapter).returncode == 0
        report = lab / "work" / ("case" + chapter) / "result.txt"
        report.write_text("P8\nreport P8 filed\n")
        assert "Mismatch" in run("check", "case" + chapter).stderr
        print("Wrong result rejected in Chapter", chapter)
