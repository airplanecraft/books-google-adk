"""Run the claims experiment or one named action.
Book: Chapter 15, section 15.1
Run: python ch15/start.py
"""
from contextlib import closing
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from actions import perform
from ledger import connect


# region: schedule
EXPERIMENT = (
    "intake", "correct", "open", "accept", "reopen", "old",
    "open", "accept", "send", "send", "audit",
)
# Assemble your independent case here. Each name runs one operation.
MY_CASE = ()
# endregion


def execute(code: str, folder: Path, action: str = "run") -> list[str]:
    with closing(connect(folder)) as book:
        if action in ("demo", "run"):
            current = book.execute("SELECT revision FROM packets WHERE code=?",
                                   (code,)).fetchone()
            if current:
                return perform(book, folder, code, "audit")
            actions = EXPERIMENT
        elif action == "mine":
            actions = MY_CASE
        else:
            actions = (action,)
        rows = []
        for step in actions:
            rows.extend(perform(book, folder, code, step))
        return rows


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        copyfile(Path(__file__).with_name("input.json"), folder / "input.json")
        print(*execute("P7", folder), sep="\n")
