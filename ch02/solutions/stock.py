"""Report stock without treating zero as missing.
Book: Chapter 2, section 2.4
Run: python ch02/solutions/stock.py
"""
stock = {"R1": 0, "R2": 4}


def read(code: str) -> dict:
    return {"code": code, "count": stock.get(code, "unknown")}


def report(record: dict) -> str:
    return f"{record['code']} {record['count']}"


for code, expected in [("R1", "0"), ("R2", "4"), ("R3", "unknown")]:
    result = report(read(code))
    assert result == f"{code} {expected}"
    print(result)
