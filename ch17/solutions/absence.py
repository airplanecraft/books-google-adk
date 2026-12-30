"""Check that the requested filing is absent even with an unrelated filing.
Book: Chapter 17, section 17.3
Run: python ch17/solutions/absence.py
"""
import sqlite3


def check(db, request):
    assert db.execute("SELECT receipt FROM filed WHERE request=?", (request,)).fetchone() is None


if __name__ == "__main__":
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE filed(request TEXT PRIMARY KEY, receipt TEXT)")
        db.execute("INSERT INTO filed VALUES ('R2','F-R2')")
        check(db, "R1")
        assert db.execute("SELECT count(*) FROM filed").fetchone()[0] == 1
        db.execute("INSERT INTO filed VALUES ('R1','F-R1')")
        try:
            check(db, "R1")
        except AssertionError:
            print("Unrelated row allowed. Requested row caught.")
        else:
            raise AssertionError("Missed requested row.")
