"""Try a replacement key after a lost filing reply.
Book: Chapter 16, section 16.2
Run: python -m ch16.solutions.identity
"""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from ch16.register import SCHEMA, connect, file_request


def compare(second_key):
    with TemporaryDirectory() as temp, closing(connect(Path(temp)/"db")) as db:
        db.executescript(SCHEMA)
        first = file_request(db, "R1", "P7", 2, 2)
        second = file_request(db, second_key, "P7", 2, 2)
        filings = db.execute("SELECT request, receipt FROM filed ORDER BY request").fetchall()
        return first, second, filings


if __name__ == "__main__":
    for key in ("R1", "R2"):
        print(key, compare(key))
