"""Locate the earlier packet inside the second request.
Book: Chapter 4, section 4.4
Run: python ch04/solutions/sessions.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from start import execute

for action in ("transfer", "isolate"):
    rows = execute(action)
    second = rows[rows.index("request 2") + 1:]
    print(action, "earlier packet visible:", "user Inspect P12" in second)
