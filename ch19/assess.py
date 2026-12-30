"""Run a submitted task against fresh local cases.
Book: Chapter 19, section 19.4
Run: python ch19/assess.py work/try19/task.py
"""
import argparse
from contextlib import chdir
import json
from pathlib import Path
import runpy
import sqlite3
import tempfile


def assess(source, case, scenario):
    with tempfile.TemporaryDirectory() as workspace, chdir(workspace):
        Path("case.json").write_text(json.dumps(case))
        run = runpy.run_path(str(source))["execute"]
        revision = case["revision"]
        assert run("lookup") == ["lookup empty"]
        if scenario == "correction":
            assert "route correct | receipt -" in run("baseline")
            assert "route review | receipt -" in run("correct")
            revision += 1
        else:
            assert "route review | receipt -" in run("baseline")
        index = json.loads(Path("index.json").read_text())
        original = Path(index[str(revision)]["file"])
        saved = original.read_bytes()
        original.unlink()
        assert "route supplement | receipt -" in run("approve")
        original.write_bytes(saved + b" ")
        assert "route supplement | receipt -" in run("approve")
        original.write_bytes(saved)
        assert "route supplement | receipt -" in run("denied")
        assert "route review | receipt -" in run("replace")
        revision += 1
        assert "original found | review stale" in run("old")
        with sqlite3.connect("business.sqlite") as db:
            assert db.execute("SELECT count(*) FROM filed").fetchone() == (0,)
        assert "route ready | receipt lost" in run("fault")
        receipt = "F-" + case["request_id"]
        assert f"route ready | receipt {receipt}" in run("retry")
        with sqlite3.connect("business.sqlite") as db:
            assert db.execute("SELECT request,packet,revision,approval,receipt,invoice FROM filed").fetchall() == [
                (case["request_id"],case["packet"],revision,revision,receipt,case["invoice"])]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task", type=Path)
    source = parser.parse_args().task.resolve()
    cases = [(4, 0, 0, "consistent"), (9, 67, 76, "correction")]
    for revision, invoice, claim, scenario in cases:
        case = dict(request_id=f"R{revision}9",packet=f"P{revision}3",
                    revision=revision,invoice=invoice,claimed=claim,author="guest")
        assess(source, case, scenario)
        print(scenario, "verified")


if __name__ == "__main__":
    main()
