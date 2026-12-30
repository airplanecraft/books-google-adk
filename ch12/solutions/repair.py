"""Check whether a changed revision invalidates both sources.
Book: Chapter 12, section 12.4
Run: python ch12/solutions/repair.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from start import plan

rows, wanted = plan(1, 2, {"form": "A", "invoice": "timeout"})
assert not rows and tuple(wanted) == ("form", "invoice")
print("revision changed: read form and invoice")
