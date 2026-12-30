"""Exercise both chapters from a temporary copy.
Book: Chapter 2, section 2.4
Run: python tests/test_lab.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


with tempfile.TemporaryDirectory() as temp:
    root = Path(temp, "lab")
    shutil.copytree(Path(__file__).resolve().parents[1], root,
                    ignore=shutil.ignore_patterns(".venv", "work", "__pycache__"))

    def lab(args: str, ok: bool = True) -> str:
        p = subprocess.run([sys.executable, "lab.py", *args.split()],
                           cwd=root, text=True, capture_output=True)
        assert (p.returncode == 0) == ok, (args, p.stdout, p.stderr)
        return p.stdout + p.stderr

    lab("doctor")
    lab("start 01 --work one")
    lab("start 01 --work one", False)
    lab("check one", False)
    assert "found=True" in lab("demo one")
    assert "found=False" in lab("run one --code P8")
    lab("check one")
    assert "found=False" in lab("run one --code P53")
    lab("check one")
    lab("run one --code 7", False)
    lab("check one", False)
    lab("start 02 --work two")
    assert "missing" in lab("demo two")
    assert "read" in lab("run two")
    lab("check two")
    task = root / "work/two/task.py"
    good = task.read_text()
    task.write_text(good.replace('record["code"]', 'record["label"]'))
    assert "KeyError" in lab("run two", False)
    lab("check two", False)
    task.write_text(good)
    lab("run two --code P21")
    lab("check two")
    for name in ("ch01/solutions/exact.py", "ch01/solutions/library.py",
                 "ch02/solutions/repair.py", "ch02/solutions/stock.py"):
        file = root / name
        subprocess.run([sys.executable, str(file)], check=True, cwd=root)
    print("lab tests passed")
