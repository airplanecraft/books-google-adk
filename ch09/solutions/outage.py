"""Compare a truncated receipt with two complete transfer runs.
Book: Chapter 9, section 9.4
Run: python ch09/solutions/outage.py work/try09
"""
import contextlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from start import execute

with contextlib.chdir(sys.argv[1]):
    success = execute("transfer")
    stopped = execute("closed")
    prefix = success[:2]
    print(*prefix, sep="\n")
    print("same prefix:", prefix == stopped[:2])
    print("receipt alone: final author unknown")
    print("complete success:", success[-1])
    print("complete interruption:", stopped[-1])
