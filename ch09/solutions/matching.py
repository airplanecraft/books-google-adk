"""Compare the fields disclosed by two calls with the changed input.
Book: Chapter 9, section 9.3
Run: python ch09/solutions/matching.py work/try09
"""
import contextlib
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from start import execute

packet = json.loads((Path(sys.argv[1]) / "packet.json").read_text())
packet["revision"] += 1
packet["contact"] = "nightshift"
with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
    Path("packet.json").write_text(json.dumps(packet))
    print(execute("transfer")[0])
    print(execute("baseline")[0])
    print(f"input revision={packet['revision']} contact={packet['contact']}")
