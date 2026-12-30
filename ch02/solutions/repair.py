"""Recover a field from a stored record.
Book: Chapter 2, section 2.4
Run: python ch02/solutions/repair.py
"""
record = {"code": "P8", "status": "missing"}
try:
    print(record["label"])
except KeyError as error:
    print(f"Missing key: {error}")
else:
    raise AssertionError("The wrong field should fail")
assert record["status"] == "missing"
print("report", record["code"], record["status"])
