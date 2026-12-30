"""Check the received observations and the desk reached for an exercise run.
Book: Chapter 11, section 11.3
Run: python lab.py check try11
"""
import json


def verify(action, rows, folder) -> bool:
    data = json.loads((folder / "slips.json").read_text())
    reads = data["reads"]
    if action == "conflict":
        reads["B"]["units"] = 10
    elif action == "absent":
        reads["B"] = None
    elif action == "mixed":
        reads["A"] = None
        reads["B"] = {"error": "timeout"}
    elif action == "fault":
        reads["B"] = {"error": "timeout"}
    elif action == "swapped":
        reads["B"]["source"] = "A"
    elif action != "baseline":
        return False
    expected, values = [], []
    fault = absent = False
    for name, revision in data["expected"].items():
        record = reads.get(name, {"error": "no-response"})
        if record is None:
            note = "absent"
            absent = True
        else:
            reason = record.get("error")
            for field, wanted in (("source", name), ("packet", data["packet"]),
                                  ("revision", revision)):
                if not reason and record.get(field) != wanted:
                    reason = field
            count = record.get("units")
            if not reason and (type(count) != int or count < 0):
                reason = "units"
            fault |= bool(reason)
            note = "fault:" + reason if reason else f"valid units={count}"
            if not reason:
                values.append(count)
        expected.append(f"{name}@{revision} {note}")
    route = ("investigate" if fault else "request_evidence" if absent else
             "conflict" if len(set(values)) > 1 else "ready")
    return rows == [*expected, "route " + route, "end " + route]
