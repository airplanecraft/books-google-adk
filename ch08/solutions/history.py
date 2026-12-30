"""Replay two historical packets with the same case number.
Book: Chapter 8, section 8.3
Run: python ch08/solutions/history.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from start import traverse


def history() -> list[str]:
    observed = []
    for version, invoice in [(1, "B"), (2, "A")]:
        items = [{"case": "P7", "source": source, "revision": version,
                  "raw": f"Device {value}", "value": value}
                 for source, value in [("form", "A"), ("invoice", invoice)]]
        packet = {"case": "P7", "revision": version, "items": items}
        observed.append(f"P7 r{version}")
        asyncio.run(traverse(packet, observed))
    return observed


if __name__ == "__main__":
    print(*history(), sep="\n")
