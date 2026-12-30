"""Trusted resources for a one-operator claims desk.
Book: Chapter 19, section 19.3
Run: python lab.py run try19 --action inspect
"""
import hashlib
import json
from pathlib import Path
import sqlite3

def load(name):
    return json.loads(Path(name).read_text())


def save(name, data):
    Path(name).write_text(json.dumps(data, indent=2) + "\n")


class Store:
    def __init__(self, db):
        self.db = db
        db.execute("""CREATE TABLE IF NOT EXISTS filed
            (request PRIMARY KEY, packet, revision, approval, receipt, invoice)""")

    def commit(self, request):
        key = request["request_id"]
        payload = (request["packet"], request["revision"], request["approval"],
                   "F-" + key, request["invoice"])
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            prior = self.db.execute(
                "SELECT packet, revision, approval, receipt, invoice FROM filed WHERE request=?",
                (key,)).fetchone()
            if prior and prior != payload:
                raise ValueError("request payload conflict")
            if not prior:
                if request["revision"] != load("current.json")["revision"] or (
                        request["approval"] != request["revision"]):
                    raise ValueError("approval expired")
                self.db.execute("INSERT INTO filed VALUES (?,?,?,?,?,?)", (key, *payload))
        return {"receipt": payload[3]}


def attach(case, amount):
    index = load("index.json") if Path("index.json").exists() else {}
    version = len(index)
    filename = f"original-{version}.json"
    save(filename, {"amount": amount})
    index[str(case["revision"])] = dict(file=filename, packet=case["packet"],
                                        digest=hashlib.sha256(Path(filename).read_bytes()).hexdigest())
    save("index.json", index)
    save("current.json", case)


# region: resource
def read_original(case, account):
    if account != "desk":
        return None
    ref = load("index.json").get(str(case["revision"]))
    if not ref or ref["packet"] != case["packet"]:
        return None
    path = Path(ref["file"])
    if not path.is_file():
        return None
    if hashlib.sha256(path.read_bytes()).hexdigest() != ref["digest"]:
        return None
    return load(path)
# endregion


