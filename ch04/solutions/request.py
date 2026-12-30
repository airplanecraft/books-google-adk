"""Compare packets in two first-turn requests.
Book: Chapter 4, section 4.3
Run: python ch04/solutions/request.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from start import execute

for action in ("history", "transfer"):
    rows = execute(action)
    print(action, *rows[1:4], sep=" | ")
