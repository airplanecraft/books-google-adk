"""Supply synthetic delivery slips, business storage, and small public reports.
Book: Chapter 16, section 16.1
Run: python lab.py demo try16
"""
import re
import sqlite3


def slip(ref, batch, units=None):
    item = dict(ref=ref, batch=batch, raw="private dock note",
                kind="withdraw" if units is None else "arrival")
    if units is not None:
        item["units"] = units
    return item


def readable(item):
    return (isinstance(item, dict) and
            all(isinstance(item.get(k), str) and item[k].strip()
                for k in ("batch", "raw")) and
            isinstance(item.get("ref"), str) and
            re.fullmatch(r"s[0-9]+", item["ref"]) is not None and
            ((item.get("kind") == "withdraw" and "units" not in item) or
             (item.get("kind") == "arrival" and
              type(item.get("units")) is int and item["units"] > 0)))


def sample():
    return [slip("s1", "A", 6), slip("s2", "B"), slip("s3", "B", 4)]


def report(code, revision, path, units, events, count):
    refs = sorted({e["ref"] for e in events if isinstance(e, dict)
                   and isinstance(e.get("ref"), str)
                   and re.fullmatch(r"s[0-9]+", e["ref"])})
    return (f"{code} r{revision} {path} units={units} "
            f"refs={','.join(refs)} rows={count}")


class Ledger:
    def __init__(self, folder, code, revision):
        self.code = code
        self.db = sqlite3.connect(folder / "orders.db")
        self.db.executescript("""
            CREATE TABLE orders(code TEXT PRIMARY KEY, revision INTEGER);
            CREATE TABLE handoffs(code TEXT, revision INTEGER,
                                  PRIMARY KEY(code, revision));
        """)
        self.db.execute("INSERT INTO orders VALUES(?,?)", (code, revision))
        self.db.commit()

    def amend(self):
        with self.db:
            self.db.execute("UPDATE orders SET revision=revision+1 WHERE code=?",
                            (self.code,))

    def commit(self, revision):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            cursor = self.db.execute("""
                INSERT OR IGNORE INTO handoffs
                SELECT code, revision FROM orders WHERE code=? AND revision=?
            """, (self.code, revision))
            if cursor.rowcount:
                return "filed"
            existing = self.db.execute(
                "SELECT 1 FROM handoffs WHERE code=? AND revision=?",
                (self.code, revision)).fetchone()
            return "history" if existing else "stale"

    def count(self):
        return self.db.execute("SELECT count(*) FROM handoffs").fetchone()[0]
