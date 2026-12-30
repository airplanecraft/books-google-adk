"""Check the chapter 8 reference exercises.
Book: Chapter 8, section 8.4
Run: python tests/test_08_solutions.py
"""
import subprocess
import sys
from pathlib import Path


def test_08_solutions():
    root = Path(__file__).resolve().parents[1]
    for name, expected in [
        ("ch08/solutions/repair.py", ["filed r17 -> v0", "filed r26 -> v1",
                                      "review r17 v0: P7 slip A: 12 units"]),
        ("ch08/solutions/names.py", ["slip.txt 0 12 units", "count.txt 0 8 units"]),
    ]:
        script = root / name
        result = subprocess.check_output([sys.executable, str(script)], text=True)
        assert result.splitlines() == expected


if __name__ == "__main__":
    test_08_solutions()
