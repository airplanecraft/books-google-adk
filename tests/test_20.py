"""Run receiving tests against additional orders.
Book: Chapter 20, section 20.4
Run: python tests/test_20.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch20/solutions"))
import runpy
from rules import reconcile


def main():
    code = Path(__file__).resolve().parents[1]
    runpy.run_path(str(code / "ch20/solutions/catalog.py"), run_name="__main__")
    runpy.run_path(str(code / "ch20/solutions/sequence.py"), run_name="__main__")
    order = dict(product="plate", ordered=6, rates={"plate":3}, revision=3)
    arrival = dict(kind="arrive", product="plate", unit="case", count=2, batch="Z", revision=3)
    assert reconcile(order, [arrival, arrival]) == ("complete", 6)
    assert reconcile(order, [arrival, dict(arrival, count=4)]) == ("review", None)
    assert reconcile(order, [dict(arrival, revision=1)]) == ("open", 0)
    assert reconcile(order, [dict(arrival, unit="tray")]) == ("review", None)
    print("Verified independent receiving cases")


if __name__ == "__main__":
    main()
