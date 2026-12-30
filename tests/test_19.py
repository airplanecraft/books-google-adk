"""Exercise a fresh synthetic claim against an independent expectation.
Book: Chapter 19, section 19.4
Run: python tests/test_19.py
"""
import contextlib
import json
from pathlib import Path
import runpy
import sqlite3
import sys
import tempfile

lesson = Path(__file__).resolve().parents[1] / "ch19"
sys.path.insert(0, str(lesson))
from desk import load


def test_claim():
    solve = runpy.run_path(str(lesson / "solutions/claims.py"))["execute"]
    authorize = runpy.run_path(str(lesson.parent / "ch19/solutions/author.py"))["inspect"]
    with tempfile.TemporaryDirectory() as temp, contextlib.chdir(temp):
        case = dict(request_id="R83", packet="P61", revision=7, invoice=53,
                    claimed=53, author="guest")
        Path("case.json").write_text(json.dumps(case))
        assert "route review | receipt -" in solve("baseline")
        faulty = runpy.run_path(str(lesson.parent / "ch19/solutions/author.py"))["faulty_read"]
        assert faulty(dict(case, author="desk"), "guest") == {"amount": 53}
        assert authorize(case) == [(None, {"amount":53})] * 2
        assert "route supplement | receipt -" in solve("denied")
        assert "route ready | receipt F-R83" in solve("approve")
        assert "route ready | receipt F-R83" in solve("retry")
        with sqlite3.connect("business.sqlite") as db:
            assert db.execute("SELECT * FROM filed").fetchall() == [
                ("R83","P61",7,7,"F-R83",53)]
    runpy.run_path(str(lesson.parent / "ch19/solutions/packing.py"), run_name="__main__")


if __name__ == "__main__":
    test_claim()
    print("Independent claim checked")
