"""Compare approval checks on a previously unseen filing.
Book: Chapter 16, section 16.3
Run: python -m ch16.solutions.approval
"""
from contextlib import closing
from tempfile import TemporaryDirectory
from pathlib import Path
from ch16.register import SCHEMA, connect, file_request


def compare(approval, rewrite=False):
    with TemporaryDirectory() as temp, closing(connect(Path(temp)/"db")) as db:
        db.executescript(SCHEMA)
        revision, = db.execute("SELECT revision FROM authority WHERE packet='P7'").fetchone()
        submitted = revision if rewrite else approval
        reply = file_request(db, "R9", "P7", revision, submitted)
        rows = db.execute("SELECT * FROM filed").fetchall()
        expected = [("R9", "P7", 2, 2, "F-R9")] if submitted == 2 else []
        assert rows == expected
        print("review", approval, "submitted", submitted, "reply", reply, "filed", rows)
        return reply, [(row[0], row[3]) for row in rows]


if __name__ == "__main__":
    for approval, rewrite in [(1, False), (2, False), (1, True)]:
        print(approval, rewrite, compare(approval, rewrite))
