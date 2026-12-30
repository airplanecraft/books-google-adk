"""Move the failed read to the invoice, then repair it.
Book: Chapter 8, section 8.4
Run: python ch08/solutions/source_swap.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from start import execute, offline_for


def demonstrate() -> None:
    offline_for["P7"] = "invoice"
    try:
        print(*execute("P7"), sep="\n")
    finally:
        del offline_for["P7"]
    print(*execute("P7"), sep="\n")


if __name__ == "__main__":
    demonstrate()
