"""Compare the widened conflict predicate with the repaired four-row table.
Book: Chapter 11, section 11.4
Run: python ch11/solutions/equal_overlap.py
"""
for widened in (True, False):
    for state in ("equal", "different", "absent", "fault"):
        conflict = state in ("different", "equal") if widened else state == "different"
        rules = [("ready", state == "equal"), ("conflict", conflict),
                 ("request_evidence", state == "absent"), ("investigate", state == "fault")]
        hits = [desk for desk, matched in rules if matched]
        print("widened" if widened else "fixed", state, ",".join(hits), "first=" + hits[0])
