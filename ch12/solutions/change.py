"""Change one delivery in the named working fixture.
Book: Chapter 12, section 12.4
Run: python ch12/solutions/change.py work/try12 stale
"""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path)
parser.add_argument("case", choices=["stale", "lower", "absent", "repair", "third"])
args = parser.parse_args()
path = args.folder / "slips.json"
packet = json.loads(path.read_text())
if args.case == "third":
    packet["expected"]["C"] = 2
    packet["reads"]["C"] = {"source": "C", "revision": 2, "packet": "P7", "units": 10}
else:
    revision = 8 if args.case == "stale" else 9
    count = 10 if args.case == "lower" else 12
    slip = {"source": "B", "revision": revision, "packet": "P7", "units": count}
    packet["reads"]["B"] = None if args.case == "absent" else slip
path.write_text(json.dumps(packet, indent=2) + "\n")
