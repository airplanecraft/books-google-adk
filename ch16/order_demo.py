"""Run a partial shipment, a late amendment, and a fresh decision.
Book: Chapter 16, section 16.3
Run: python lab.py run try16 --code P7
"""
import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory

from order_io import Ledger, sample, slip


async def sequence(code, process):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        ledger = Ledger(folder, code, 1)
        try:
            async def visit(revision, items, pause):
                return await process(folder, ledger, revision, 10, items,
                                     "accept", pause)
            first = await visit(1, sample(), lambda: None)
            ledger.amend()
            full = [slip("s5", "A", 6), slip("s6", "C", 4)]
            second = await visit(2, full, ledger.amend)
            # An amendment adds evidence for the same delivery.
            changed = full + [slip("s7", "C", 4)]
            third = await visit(3, changed, lambda: None)
            return [first, second, third]
        finally:
            ledger.db.close()


def demonstration(code, process):
    return asyncio.run(sequence(code, process))
