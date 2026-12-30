"""Compare the saved decision records with independent expectations.
Book: Chapter 14, section 14.3
Run: python lab.py check try14
"""


def verify(code, rows):
    expected = []
    for request, revision, reason, outcome, path in [
        ("R1", 1, "conflict", "hold", "read > hold"),
        ("R2", 2, "approved", "release",
         "read > compare-revision > read-opinion > release"),
        ("R3", 3, "stale", "hold", "read > compare-revision > hold"),
        ("R4", 3, "refused", "hold",
         "read > compare-revision > read-opinion > hold"),
    ]:
        expected.extend([
            f"{code} {request} rev{revision} {reason} {outcome}",
            f"refs {code}/{revision}/form {code}/{revision}/invoice",
            "events " + path,
        ])
    return rows == expected
