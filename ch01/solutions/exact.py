"""Compare the exact keys on two slips.
Book: Chapter 1, section 1.4
Run: python ch01/solutions/exact.py
"""
registry = {"P7": "filed", "P12": "filed"}
assert "P7" in registry and "P07" not in registry
print("P7", "P7" in registry, "P07", "P07" in registry)
