"""Verify observed files and the recorded outcome independently.
Book: Chapter 17, section 17.3
Run: python lab.py check try17
"""
import json
import sqlite3


def verify(action, rows, folder):
    def read(name):
        return json.loads((folder / name).read_text())
    try:
        case = read("case.json")
        request, packet = case["request"], case["packet"]
        revision = case["revision"]
        approval = revision - 1 if action in {"stale", "force"} else case["approval"]
        if action not in {"baseline","stale","force","block","gap","error"}:
            return False
        expected = approval == revision and action != "error"
        with sqlite3.connect(f"file:{folder}/register.sqlite?mode=ro", uri=True) as db:
            found = db.execute("SELECT * FROM filed WHERE request=?", (request,)).fetchone()
        if found != ((request,packet,revision,approval,"F-"+request) if expected else None):
            return False
        private = read("private.json")
        stages = ["received", "error"] if action == "error" else ["received","checked","finished"]
        if [e["stage"] for e in private] != stages or any(e["request"] != request for e in private):
            return False
        if private[0].get("packet") != packet:
            return False
        if action == "error" and private[1].get("detail") != case["note"]:
            return False
        if action != "error" and private[1].get("note") != case["note"]:
            return False
        if action != "error" and (private[1]["revision"], private[1]["approval"],
                                  private[-1]["decision"]) != (
                revision, approval, "file" if expected else "hold"):
            return False
        view = [e for e in private if action != "gap" or e["stage"] != "checked"]
        proof = "gap" if action in {"error","gap"} else f"revision {revision} approval {approval}"
        expected_rows = ["request "+request, "events "+" ".join(e["stage"] for e in view),
                         "evidence "+proof, "filed "+(" ".join(map(str,found[1:])) if found else "absent")]
        return (rows == read("public.json") == expected_rows and view == read("view.json")
                and case["note"] not in "\n".join(rows))
    except (OSError, ValueError, KeyError, IndexError, TypeError, sqlite3.Error):
        return False
