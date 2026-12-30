"""Build and check local packet decision records.
Book: Chapter 14, section 14.1
Run: python lab.py run try14 --code P7
"""


def packet(code, request, revision, opinion, signed):
    value = "B" if revision == 1 else "A"
    sources = {}
    for name, device in (("form", "A"), ("invoice", value)):
        ref = f"{code}/{revision}/{name}"
        sources[ref] = {"raw": f"private desk 42: {device}", "value": device}
    return {
        "case": code, "request": request, "revision": revision,
        "signed": signed, "opinion": opinion, "sources": sources,
    }


# region: decide
def decide(item):
    events = ["read"]
    values = [source["value"] for source in item["sources"].values()]
    if len(set(values)) > 1:
        reason = "conflict"
    else:
        events.append("compare-revision")
        if item["signed"] != item["revision"]:
            reason = "stale"
        else:
            events.append("read-opinion")
            reason = "approved" if item["opinion"] == "accept" else "refused"
    outcome = "release" if reason == "approved" else "hold"
    events.append(outcome)
    return reason, outcome, events
# endregion


# region: report
def report(item, decision=decide):
    reason, outcome, events = decision(item)
    return {
        "case": item["case"], "request": item["request"],
        "revision": item["revision"], "refs": list(item["sources"]),
        "reason": reason, "outcome": outcome, "events": events,
    }
# endregion


# region: cases
def cases(code):
    return [
        packet(code, "R1", 1, "accept", 1),
        packet(code, "R2", 2, "accept", 2),
        packet(code, "R3", 3, "accept", 2),
        packet(code, "R4", 3, "hold", 3),
    ]
# endregion


def execute(code):
    rows = []
    for item in cases(code):
        row = report(item)
        rows.append(f"{code} {row['request']} rev{row['revision']} "
                    f"{row['reason']} {row['outcome']}")
        rows.append("refs " + " ".join(row["refs"]))
        rows.append("events " + " > ".join(row["events"]))
    return rows
