"""Break the status lookup, then check the original and shortened reports.
Book: Chapter 2, section 2.4
Run: python ch02/solutions/repair.py
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as temp:
    lab = Path(temp) / "lab"
    lab.mkdir()
    shutil.copy(root / "lab.py", lab)
    shutil.copytree(root / "ch02", lab / "ch02")

    def run(*args: str, success: bool = True) -> str:
        result = subprocess.run([sys.executable, "lab.py", *args],
                                cwd=lab, capture_output=True, text=True)
        assert result.returncode == (0 if success else 1), result.stderr
        return result.stdout

    run("start", "02", "--work", "exercise")
    folder = lab / "work" / "exercise"

    task = folder / "task.py"
    original = task.read_text()
    task.write_text(original.replace('record["status"]', 'record["state"]'))
    failed = run("run", "exercise", "--code", "P8", success=False)
    assert "KeyError: 'state'" in failed
    print(failed.strip())
    task.write_text(original)
    run("run", "exercise", "--code", "P12")
    run("check", "exercise")
    receipt = folder / "history" / "2.txt"
    shortened = folder / "review-copy.txt"
    shortened.write_text(receipt.read_text().splitlines()[0] + "\n")
    print("Copy identifies", shortened.read_text().strip(), "but cannot establish completion.")
    assert receipt.read_text().splitlines() == ["P12", "report P12 filed"]
    print("Original:", receipt.read_text().splitlines())
