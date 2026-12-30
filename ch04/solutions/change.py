"""Apply this instruction in work/try04/task.py, Chapter 4, exercise 1.
Book: Chapter 4, section 4.4
Run: python ch04/solutions/change.py
"""
INSTRUCTION = "Desk: repeat the packet number."


if __name__ == "__main__":
    from pathlib import Path
    import runpy
    root = Path(__file__).resolve().parents[1]
    execute = runpy.run_path(str(root / "start.py"))["execute"]
    execute.__globals__["INSTRUCTION"] = INSTRUCTION
    rows = execute("P07")
    assert runpy.run_path(str(root / "check.py"))["verify"]("P07", rows)
    print(*rows, sep="\n")
