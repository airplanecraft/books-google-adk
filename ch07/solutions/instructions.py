"""Compare delivery instructions with missing evidence.
Book: Chapter 7, section 7.4
Run: python ch07/solutions/instructions.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from start import compare

for pair in [(None, None), ("rear door", None), ("rear door", "rear door"),
             ("rear door", "front desk")]:
    print(pair, compare(*pair))
