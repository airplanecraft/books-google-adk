"""Compare completed receipts for two spellings of a packet number.
Book: Chapter 1, section 1.4
Run: python ch01/solutions/exact.py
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
    shutil.copytree(root / "ch01", lab / "ch01")

    def run(*args: str, success: bool = True) -> str:
        result = subprocess.run([sys.executable, "lab.py", *args],
                                cwd=lab, capture_output=True, text=True)
        assert result.returncode == (0 if success else 1), result.stderr
        return result.stdout

    run("start", "01", "--work", "exercise")
    folder = lab / "work" / "exercise"

    for number, code in enumerate(["P7", "P07"], 1):
        run("run", "exercise", "--code", code)
        run("check", "exercise")
        receipt = (folder / "history" / f"{number}.txt").read_text().splitlines()
        assert receipt == [code, f"search code={code} found={code == 'P7'}"]
        print(number, *receipt)
    print("Both inputs use digits. Only P7 is an exact key in the register.")
