"""Convert a packing slip with a per-item rate.
Book: Chapter 19, section 19.2
Run: python ch19/solutions/packing.py
"""


def pieces(item, boxes, rates):
    if item not in rates:
        return None
    return boxes * rates[item]


if __name__ == "__main__":
    rates = {"gasket": 4, "pin": 8}
    assert pieces("pin", 3, rates) == 24
    assert pieces("gasket", 3, rates) == 12
    assert pieces("washer", 3, rates) is None
    flat_rate = lambda boxes: boxes * rates["gasket"]
    assert flat_rate(3) != pieces("pin", 3, rates)
    assert flat_rate(3) != pieces("washer", 3, rates)
    print("Three packing decisions checked")
