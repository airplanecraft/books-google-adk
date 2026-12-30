"""Change the event author while keeping the resource principal fixed.
Book: Chapter 19, section 19.4
Run: python tests/test_19.py
"""
from desk import read_original


def inspect(case):
    result = []
    for author in ("desk", "guest"):
        changed = dict(case, author=author)
        result.append((read_original(changed, "guest"), read_original(changed, "desk")))
    return result


def faulty_read(case, account):
    return read_original(case, case["author"])
