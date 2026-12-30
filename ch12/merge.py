"""Match each returned slip to the original source request.
Book: Chapter 12, section 12.4
Run: python lab.py run try12
"""
# region: merge
def combine(packet: dict, results: dict) -> list[str]:
    rows, counts, states = [], [], []
    for slot, revision in sorted(packet["expected"].items()):
        reply = results.get(slot, {"error": "no-response"})
        if reply is None:
            state = "absent"
        elif "error" in reply:
            state = reply["error"]
        elif (reply.get("source") != slot
              or reply.get("packet") != packet["packet"]
              or reply.get("revision") != revision):
            state = "identity-mismatch"
        elif type(reply.get("units")) is not int or reply["units"] < 0:
            state = "invalid-units"
        else:
            counts.append(reply["units"])
            state = "valid"
        states.append(state)
        detail = f" units={counts[-1]}" if state == "valid" else ""
        rows.append(f"{slot}@{revision} {state}{detail}")
    if any(state not in {"valid", "absent"} for state in states):
        route = "investigate"
    elif "absent" in states:
        route = "request_evidence"
    elif len(set(counts)) == 1:
        route = "ready"
    else:
        route = "conflict"
    return [*rows, "route " + route]
# endregion
