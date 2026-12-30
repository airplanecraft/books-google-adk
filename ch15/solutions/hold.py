"""Keep a refused packet at zero business rows.
Book: Chapter 15, section 15.3
Run: python ch15/solutions/hold.py
"""
import sys
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

lesson = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(lesson))
from start import execute


def main() -> None:
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        copyfile(lesson / "input.json", folder / "input.json")
        for action in ("intake", "correct", "open", "hold", "send", "audit"):
            print(*execute("P38", folder, action), sep="\n")


if __name__ == "__main__":
    main()
