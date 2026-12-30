"""A two-connection SQLite filing register.
Book: Chapter 16, section 16.3
Run: python lab.py run try16
"""
import sqlite3

SCHEMA = """
CREATE TABLE authority(packet TEXT PRIMARY KEY, revision INTEGER NOT NULL);
INSERT INTO authority VALUES ('P7', 2);
CREATE TABLE filed(request TEXT PRIMARY KEY NOT NULL, packet TEXT NOT NULL,
                   revision INTEGER NOT NULL, approval INTEGER NOT NULL,
                   receipt TEXT NOT NULL UNIQUE);
"""


def connect(path):
    return sqlite3.connect(path, isolation_level=None, timeout=0)


# region: file
def file_request(db, request, packet, revision, approval):
    try:
        db.execute("BEGIN IMMEDIATE")
    except sqlite3.OperationalError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_BUSY:
            return "busy"
        raise
    try:
        old = db.execute(
            "SELECT packet, revision, approval, receipt "
            "FROM filed WHERE request=?",
            (request,),
        ).fetchone()
        if old:
            db.rollback()
            if old[:3] == (packet, revision, approval):
                return "recovered " + old[3]
            return "conflict"
        current = db.execute("SELECT revision FROM authority WHERE packet=?",
                             (packet,)).fetchone()
        if current != (revision,) or approval != revision:
            db.rollback()
            return "stale"
        receipt = "F-" + request
        db.execute("INSERT INTO filed VALUES (?, ?, ?, ?, ?)",
                   (request, packet, revision, approval, receipt))
        db.commit()
        return "created " + receipt
    except BaseException:
        db.rollback()
        raise
# endregion


def revise(db):
    db.execute("BEGIN IMMEDIATE")
    db.execute("UPDATE authority SET revision=revision+1 WHERE packet='P7'")
    db.commit()
