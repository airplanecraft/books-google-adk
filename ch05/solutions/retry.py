"""Compare a bare outage, a handled outage and a positive stock count.
Book: Chapter 5, section 5.4
Run: python ch05/solutions/retry.py
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import runpy


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    execute = runpy.run_path(str(root / "start.py"))["execute"]
    verify = runpy.run_path(str(root / "verify.py"))["verify"]
    with TemporaryDirectory() as folder:
        task = Path(folder) / "task.py"
        source = (root / "start.py").read_text()
        task.write_text(source.replace('return {"status": "unavailable"}', "raise"))
        bare = runpy.run_path(str(task))
        try:
            bare["execute"]("offline")
        except bare["SourceDown"] as error:
            print(error, *error.__notes__, sep="\n")
        else:
            raise AssertionError("Expected SourceDown")
    for action in ("offline", "positive"):
        rows = execute(action)
        assert verify(action, rows, root)
        print(*rows, sep="\n")
