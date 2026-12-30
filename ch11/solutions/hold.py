"""Decline a same-revision review and replay that decision.
Book: Chapter 11, section 11.3
Run: python ch11/solutions/hold.py
"""
from cycle import isolated


if __name__ == "__main__":
    isolated(refusal=True)
