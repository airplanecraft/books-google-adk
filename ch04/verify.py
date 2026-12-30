"""Check observed inputs and replies against the chapter cases.
Book: Chapter 4, section 4.3
Run: python lab.py check try04
"""


def verify(action, rows, folder):
    prompts = {"baseline": "Inspect P7", "revise": "Inspect P7",
               "history": "Inspect P7", "fresh": "Inspect P7",
               "transfer": "Inspect P12", "isolate": "Inspect P12"}
    if action not in prompts:
        return False
    instruction = ("instruction Summarize the packet." if action == "revise"
                   else "instruction Record the packet.")
    user = "user " + prompts[action]
    expected = ["request 1", instruction, user, "reply Received."]
    if action in {"history", "fresh", "transfer", "isolate"}:
        expected += ["request 2", instruction]
        if action in {"history", "transfer"}:
            expected += [user, "model Received."]
        expected += ["user Which packet?", "reply Received."]
    return rows == expected
