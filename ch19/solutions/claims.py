"""A claim desk implementation for comparing completed work.
Book: Chapter 19, section 19.4
Run: python tests/test_19.py
"""
from desk import run
from resources import read_original


def decide(request, original, approval):
    if original is None:
        return "supplement"
    if original["amount"] != request["invoice"]:
        return "correct"
    if approval != request["revision"]:
        return "review"
    return "ready"


def deliver(store, request, decision):
    if decision == "ready":
        return store.commit(request)
    return {}


def execute(action: str) -> list[str]:
    return run(action, decide, deliver, read_original)
