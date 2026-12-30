"""Inspect the open order interfaces and run the synthetic delivery.
Book: Chapter 16, section 16.1
Run: python lab.py run try16 --code P7
"""
from order_demo import demonstration
from order_io import readable, report
from order_review import turn


# region: decisions
def reconcile(target, events):
    """Return (path, units). Use '?' while the quantity is unresolved."""
    return "unfinished", "?"


async def process(folder, ledger, revision, target, events, answer, on_pause):
    """Return one report. Call on_pause() once after opening a review."""
    path, units = reconcile(target, events)
    return report(ledger.code, revision, path, units, events, ledger.count())
# endregion


def execute(code: str) -> list[str]:
    return demonstration(code, process)
