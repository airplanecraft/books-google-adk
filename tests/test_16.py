"""Exercise both independent filing experiments and their counterexamples.
Book: Chapter 16, section 16.4
Run: python tests/test_16.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ch16.solutions.identity import compare as identity
from ch16.solutions.approval import compare as approval

assert identity("R1") == ("created F-R1", "recovered F-R1", [("R1", "F-R1")])
assert identity("R2") == ("created F-R1", "created F-R2", [("R1", "F-R1"), ("R2", "F-R2")])
assert approval(1) == ("stale", [])
assert approval(2) == ("created F-R9", [("R9", 2)])
assert approval(1, True) == ("created F-R9", [("R9", 2)])
print("Five exercise cases passed.")

import runpy
for example in ("ch16/solutions/identity.py", "ch16/solutions/approval.py"):
    runpy.run_path(str(Path(__file__).resolve().parents[1] / example), run_name="__main__")
