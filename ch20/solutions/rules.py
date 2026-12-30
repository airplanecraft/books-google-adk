"""Reference receiving rules.
Book: Chapter 20, section 20.4
Run: python tests/test_20.py
"""


def units(line: dict, order: dict) -> int | None:
    if line["product"] != order["product"]:
        return None
    if line["unit"] == "each":
        return line["count"]
    rate = order["rates"].get(line["product"])
    if line["unit"] == "case" and rate is not None:
        return rate * line["count"]
    return None


def reconcile(order: dict, events: list[dict]) -> tuple[str, int | None]:
    current = [event for event in events if event["revision"] == order["revision"]]
    withdrawn = {event["batch"] for event in current if event["kind"] == "withdraw"}
    batches = {}
    for event in current:
        key = event["batch"]
        if event["kind"] == "withdraw" or key in withdrawn:
            continue
        if key in batches and event != batches[key]:
            return "review", None
        batches[key] = event
    total = 0
    for event in batches.values():
        amount = units(event, order)
        if amount is None:
            return "review", None
        total += amount
    if total > order["ordered"]:
        return "review", total
    return ("complete" if total == order["ordered"] else "open"), total
