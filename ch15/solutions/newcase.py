"""Handle a late reply and retry a new case after a supplemental filing.
Book: Chapter 15, section 15.4
Run: python ch15/solutions/newcase.py
"""
import sys
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

lesson = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(lesson))
from start import execute


def main() -> None:
    actions = ("intake", "correct", "open", "reopen", "late", "old",
               "open", "accept", "send", "send", "audit")
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        copyfile(lesson / "input.json", folder / "input.json")
        for action in actions:
            print(*execute("P82", folder, action), sep="\n")


if __name__ == "__main__":
    main()
