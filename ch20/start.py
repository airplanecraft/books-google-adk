"""Implement the receiving rules.
Book: Chapter 20, section 20.1
Run: python lab.py run try20
"""
from receiving import run


def units(line: dict, order: dict) -> int | None:
    return None


def reconcile(order: dict, events: list[dict]) -> tuple[str, int | None]:
    return "unfinished", None


def execute(action: str) -> list[str]:
    return run(action, units, reconcile)
