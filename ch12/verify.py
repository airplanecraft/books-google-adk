"""Check the observed schedule and source evidence against the current fixture.
Book: Chapter 12, section 12.4
Run: python lab.py check try12
"""
import json


def verify(action, rows, folder) -> bool:
    packet = json.loads((folder / "slips.json").read_text())
    slots = list(packet["expected"])
    if not slots or action not in {"baseline", "serial", "reverse", "timeout"}:
        return False
    order = slots[::-1] if action == "reverse" else slots
    if action == "serial":
        expected = [event + slot for slot in slots for event in ("start ", "finish ")]
    else:
        expected = ["start " + slot for slot in slots] + ["finish " + slot for slot in order]
    counts = set()
    fault = missing = False
    for slot in sorted(slots):
        revision = packet["expected"][slot]
        reply = packet["reads"].get(slot, {"error": "no-response"})
        if action == "timeout" and slot == "B":
            status = "timeout"
        elif reply is None:
            status = "absent"
            missing = True
        elif "error" in reply:
            status = reply["error"]
        elif any(reply.get(key) != value for key, value in
                 [("source", slot), ("revision", revision), ("packet", packet["packet"])]):
            status = "identity-mismatch"
        elif type(reply.get("units")) is not int or reply["units"] < 0:
            status = "invalid-units"
        else:
            counts.add(reply["units"])
            status = f"valid units={reply['units']}"
        if status != "absent" and not status.startswith("valid units="):
            fault = True
        expected.append(f"{slot}@{revision} {status}")
    route = "ready" if len(counts) == 1 else "conflict"
    if missing:
        route = "request_evidence"
    if fault:
        route = "investigate"
    return rows == [*expected, "route " + route]
