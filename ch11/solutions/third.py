"""Add a required signed delivery slip to a working fixture.
Book: Chapter 11, section 11.4
Run: python ch11/solutions/third.py work/try11 0
"""
import argparse
import json
from pathlib import Path


def add(folder: Path, count: int) -> None:
    file = folder / "slips.json"
    packet = json.loads(file.read_text())
    packet["expected"]["C"] = 2
    packet["reads"]["C"] = {"source": "C", "packet": packet["packet"],
                            "revision": 2, "units": count}
    file.write_text(json.dumps(packet, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("units", type=int)
    args = parser.parse_args()
    add(args.folder, args.units)
