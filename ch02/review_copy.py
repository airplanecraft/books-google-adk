"""Shorten a copy of the recorded P8 report.
Book: Chapter 2, section 2.4
Run: python ch02/review_copy.py
"""
from pathlib import Path
from shutil import copyfile

folder = Path("work/try02")
original = folder / "history" / "3.txt"
copy = folder / "review-copy.txt"
copyfile(original, copy)
lines = copy.read_text().splitlines()
assert len(lines) == 2
copy.write_text(lines[0] + "\n")
print("copy:", copy.read_text().splitlines())
print("original:", original.read_text().splitlines())
