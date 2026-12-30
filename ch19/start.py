"""Wire claim decisions to durable delivery.
Book: Chapter 19, section 19.1
Run: python lab.py run try19
"""
from desk import run
from resources import read_original


def decide(request, original, approval):
    # Return a route using the contract in Section 19.1.
    return "unwired"


def deliver(store, request, decision):
    # Return a receipt dictionary or an empty dictionary.
    return {}


def execute(action: str) -> list[str]:
    return run(action, decide, deliver, None)
