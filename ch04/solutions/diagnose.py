"""Compare the two inputs from Chapter 4, exercise 2.
Book: Chapter 4, section 4.4
Run: python ch04/solutions/diagnose.py
"""
import runpy
from pathlib import Path


def compare():
    execute = runpy.run_path(str(Path(__file__).resolve().parents[1] / "start.py"))["execute"]
    first, second = execute("P12"), execute("P120")
    assert first[0] == second[0]
    assert first[1] == "message user P12"
    assert second[1] == "message user P120"
    assert first[2] == second[2] == "event intake received"
    return first, second


if __name__ == "__main__":
    for rows in compare():
        print(*rows, sep="\n")
