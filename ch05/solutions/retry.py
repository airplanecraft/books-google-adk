"""Check an outage and a zero independently.
Book: Chapter 5, section 5.4
Run: python ch05/solutions/retry.py
"""
from pathlib import Path
import runpy

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    execute = runpy.run_path(str(root / "start.py"))["execute"]
    verify = runpy.run_path(str(root / "check.py"))["verify"]
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as folder:
        task = Path(folder) / "task.py"
        source = (root / "start.py").read_text()
        task.write_text(source.replace("func=lookup", "func=stock"))
        direct = runpy.run_path(str(task))
        try:
            direct["execute"]("P9")
        except direct["SourceDown"] as error:
            print("SourceDown:", error)
        else:
            raise AssertionError("Expected SourceDown")
    for code in ["P9", "P7"]:
        rows = execute(code)
        assert verify(code, rows)
        print(*rows, sep="\n")
