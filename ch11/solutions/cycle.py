"""Exercise a revision, a replay, a wrong actor and a valid handoff.
Book: Chapter 11, section 11.4
Run: python ch11/solutions/cycle.py
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]


def edit(path, **fields):
    data = json.loads(path.read_text())
    data.update(fields)
    path.write_text(json.dumps(data))


def walk(root, refusal=False):
    def lab(*args):
        rows = subprocess.check_output(
            [sys.executable, str(root / "lab.py"), *args], text=True,
        ).splitlines()
        print(*rows, sep="\n")
        return rows

    lab("start", "11", "--work", "trial")
    folder = root / "work/trial"
    reply = folder / "answer.json"

    def action(name):
        return lab("run", "trial", "--action", name)

    action("start")
    if refusal:
        edit(reply, decision="hold")
        row = "index P7-r2 hold submitted=2 checked=2 decision=hold"
        assert row in action("answer")
    else:
        edit(folder / "current.json", revision=3)
        row = "index P7-r2 stale submitted=2 checked=3 decision=accept"
        assert row in action("answer")
        action("start")
        assert "stop: already answered" in action("answer")
        shutil.copyfile(folder / "ticket.json", reply)
        edit(reply, actor="clerk")
        assert "stop: forbidden" in action("answer")
        edit(reply, actor="reviewer")
        assert "handoff P7 revision=3" in action("answer")
    final = action("answer")
    assert "stop: already answered" in final
    handoffs = [row for row in final if row.startswith("handoff ")]
    assert len(handoffs) == (0 if refusal else 1)
    lab("check", "trial")


def isolated(refusal=False):
    with TemporaryDirectory() as directory:
        root = Path(directory)
        shutil.copy(ROOT / "lab.py", root)
        shutil.copytree(ROOT / "ch11", root / "ch11")
        walk(root, refusal)


if __name__ == "__main__":
    isolated()
