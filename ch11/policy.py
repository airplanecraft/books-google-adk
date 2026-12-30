"""Inspect fixture responses against the request that produced each one.
Book: Chapter 11, section 11.2
Run: python lab.py run try11
"""
import json
from pathlib import Path


def load(action: str) -> dict:
    packet = json.loads(Path("slips.json").read_text())
    reads = packet["reads"]
    if action == "conflict":
        reads["B"]["units"] = 10
    elif action == "absent":
        reads["B"] = None
    elif action == "fault":
        reads["B"] = {"error": "timeout"}
    elif action == "swapped":
        reads["B"]["source"] = "A"
    elif action == "mixed":
        reads["A"] = None
        reads["B"] = {"error": "timeout"}
    elif action not in ("baseline", "demo"):
        raise ValueError("Unknown action: " + action)
    return packet


# region: inspect
def inspect(slot: str, response: dict | None, packet: dict) -> str:
    if response is None:
        return "absent"
    if "error" in response:
        return "fault:" + response["error"]
    if response.get("source") != slot:
        return "fault:source"
    if response.get("packet") != packet["packet"]:
        return "fault:packet"
    if response.get("revision") != packet["expected"][slot]:
        return "fault:revision"
    units = response.get("units")
    if type(units) is not int or units < 0:
        return "fault:units"
    return "valid"
# endregion


# region: choose
def choose(states: list[str], counts: list[int]) -> str:
    if any(state.startswith("fault:") for state in states):
        return "investigate"
    if "absent" in states:
        return "request_evidence"
    if len(set(counts)) > 1:
        return "conflict"
    return "ready"
# endregion
