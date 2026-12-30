"""Check four repair estimates.
Book: Chapter 14, section 14.4
Run: python ch14/solutions/estimate.py
"""
import hashlib


def decide(saved, reopened, current):
    if reopened is None or hashlib.sha256(reopened).hexdigest() != saved["digest"]:
        return "pending"
    return "ready" if saved["revision"] == current else "stale"


if __name__ == "__main__":
    original = b"Part and labor: 90"
    saved = dict(revision=3, digest=hashlib.sha256(original).hexdigest())
    for data, rev, result in [(None, 3, "pending"), (b"part only", 3, "pending"),
                              (original, 4, "stale"), (original, 3, "ready")]:
        assert decide(saved, data, rev) == result
        print(result)
