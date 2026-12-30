"""Verify who answers two service requests.
Book: Chapter 7, section 7.4
Run: python ch07/solutions/service.py
"""
import asyncio
import runpy
from pathlib import Path

observe = runpy.run_path(str(Path(__file__).parents[1] / "start.py"))["observe"]


def compare():
    evidence = "P12 revision=1 form=A invoice=B"
    for job, route, author in [("estimate", "consult", "intake"),
                               ("appeal", "transfer", "desk")]:
        rows = asyncio.run(observe(route, evidence))
        assert rows[-1].split()[1] == author
        call = next(row for row in rows if row.startswith("call "))
        print(job, call.split()[2], rows[-1].split()[1])


if __name__ == "__main__":
    compare()
