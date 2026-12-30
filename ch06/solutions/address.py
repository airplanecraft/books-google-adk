"""Compare shipping addresses from two named documents.
Book: Chapter 6, section 6.4
Run: python ch06/solutions/address.py
"""
from pathlib import Path
from runpy import run_path

review = run_path(str(Path(__file__).resolve().parents[1] / "start.py"))["review"]
for revision, value, expected in [
    (1, '"19 Elm St"', "conflict"),
    (2, '"17 Elm St"', "awaiting review"),
    (3, 'null', "incomplete"),
]:
    docs = [("form", '{"address":"17 Elm St"}'),
            ("invoice", '{"address":' + value + '}')]
    rows = review("P32", revision, docs, "address")
    assert rows[-1] == f"P32 r{revision} {expected}"
    print(*rows, sep="\n")
