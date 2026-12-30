"""Test a withdrawn batch whose two delivery slips disagree.
Book: Chapter 16, section 16.4
Run: python ch16/solutions/counterexample.py
"""
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from order_io import slip


def test(reconcile):
    events = [slip("s1", "A", 8), slip("s2", "Z"), slip("s3", "Z", 1),
              slip("s4", "Z", 2)]
    for ordering in [events, events[::-1]]:
        assert reconcile(8, ordering) == ("review", "?")


if __name__ == "__main__":
    from order import reconcile
    test(reconcile)
    print("Withdrawn conflicting batch still needs review.")
