"""Check which evidence a review returned.
Book: Chapter 8, section 8.3
Run: python lab.py check try08
"""
import json


def verify(action, rows, folder):
    first, second = json.loads((folder / "packet.json").read_text())
    revisions = [first["revision"], second["revision"]]
    if len(set(revisions)) != 2:
        return False
    expected = [f"filed r{revision} -> v{i}"
                for i, revision in enumerate(revisions)]
    if action == "controls":
        expected += ["original service, red: absent",
                     "fresh service, blue: absent",
                     f"original service, blue: {first['text']}"]
    elif action in {"baseline", "guess"}:
        expected += [f"review r{revisions[0]} v0: {first['text']}",
                     f"latest: {second['text']}"]
    else:
        return False
    return rows == expected
