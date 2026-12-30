"""Compare arrival-order handling under permutation.
Book: Chapter 20, section 20.3
Run: python ch20/solutions/sequence.py
"""
from itertools import permutations
from rules import reconcile


def compare():
    order = dict(revision=2, product="pin", ordered=4, rates={})
    first = dict(kind="arrive", revision=2, batch="A", product="pin", count=2, unit="each")
    second = dict(first, batch="B", count=4)
    cancel = dict(kind="withdraw", revision=2, batch="A")
    failures = 0
    for events in permutations((first, second, cancel)):
        assert reconcile(order, events) == ("complete", 4)
        live = {}
        for item in events:
            if item["kind"] == "withdraw":
                live.pop(item["batch"], None)
            else:
                live[item["batch"]] = item["count"]
        failures += sum(live.values()) != 4
    assert failures == 3
    print("permutations", 6, "faulty totals", failures)


if __name__ == "__main__":
    compare()
