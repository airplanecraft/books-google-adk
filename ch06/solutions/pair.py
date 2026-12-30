"""Reject a pair assembled from different revisions or one source.
Book: Chapter 6, section 6.3
Run: python ch06/solutions/pair.py
"""
from pathlib import Path
from runpy import run_path

lab = run_path(str(Path(__file__).resolve().parents[1] / "start.py"))
def record(source, revision):
    data = lab["candidate"]("P31", source, revision, '{"device":"A"}')
    return lab["Evidence"].model_validate(data)

for source, revision, expected in [
    ("invoice", 2, "incomplete"),
    ("form", 1, "incomplete"),
    ("invoice", 1, "awaiting review"),
]:
    result = lab["compare"]("P31", 1, [record("form", 1), record(source, revision)])
    assert result == expected
    print("P31 r1 form with", source, f"r{revision}:", result)
