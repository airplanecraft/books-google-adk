"""Check a review experiment against its packet and expected decision.
Book: Chapter 13, section 13.4
Run: python lab.py check try13
"""
import json


def verify(action, rows, folder):
    p = json.loads((folder / "packet.json").read_text())
    gates = {"baseline": ["deliver"], "duplicate": ["deliver", "already decided"],
             "refuse": ["deliver"], "silent": ["no reply"], "stale": ["revision changed"],
             "wrong-id": ["wrong id"], "other-call": ["wrong session"], "wrong-source": ["wrong source"],
             "wrong-name": ["wrong name"], "wrong-case": ["wrong case"],
             "unknown": ["unknown choice"]}
    if action not in gates:
        return False
    sent = int("deliver" in gates[action])
    status = "refused" if action == "refuse" else ("ready" if sent else "pending")
    return rows == [f"{p['case']} {p['source']} r{p['revision']}: {p['body']}",
                    "pending call: adk_request_input | id present: True",
                    *(["second session, same call id: True"] if action == "other-call" else []),
                    *["preflight: " + gate for gate in gates[action]],
                    f"responses sent: {sent}", f"case status: {status}"]
