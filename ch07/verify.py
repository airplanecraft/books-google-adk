"""Check the saved evidence against the current source slips.
Book: Chapter 7, section 7.2
Run: python lab.py check try07
"""
import json
import re


def verify(action, rows, folder):
    special = {
        "address": ["delivery A='14 Elm St' B=None", "address decision=incomplete"],
        "address-pair": ["delivery A='14 Elm St' B='41 Elm St'", "address decision=conflict"],
        "identifiers": ["raw='007' integer-v0=7 identity-v1='007'",
                        "raw='7' integer-v0=7 identity-v1='7'",
                        "integer-v0=agree", "identity-v1=conflict"],
    }
    if action in special:
        return rows == special[action]
    if action not in ("baseline", "missing", "wrong-type"):
        return False
    try:
        slips = json.loads((folder / "slips.json").read_text())
        if [s["source"] for s in slips] != ["A", "B"]:
            return False
        expected = []
        values = []
        for s in slips:
            ref = f"{s['source']}@{s['revision']}"
            packet, marker, letter, digits, unit = s["text"].split()
            if (marker, letter, unit) != ("slip", s["source"] + ":", "units"):
                return False
            if not re.fullmatch(r"P[0-9]+", packet) or not re.fullmatch(r"[0-9]+", digits):
                return False
            units = int(digits)
            candidate = dict(packet=packet, units=units)
            status = f"accepted {ref} {packet} units={units}"
            if action != "baseline" and s["source"] == "B":
                if action == "missing":
                    del candidate["units"]
                    status = f"reject {ref} units missing"
                else:
                    candidate["units"] = str(units)
                    status = f"reject {ref} units int_type"
            values.append((packet, units))
            expected.extend([f"original {ref} | {s['text']}",
                             f"candidate {ref} | {json.dumps(candidate)}", status])
        if action != "baseline":
            decision = "incomplete"
        elif values[0][0] != values[1][0]:
            decision = "different-packets"
        else:
            decision = "agree" if values[0] == values[1] else "conflict"
        return rows == expected + ["units decision=" + decision]
    except (ValueError, KeyError, TypeError, OSError):
        return False
