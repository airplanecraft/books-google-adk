"""Check a missing packet lookup and its subsequent recall.
Book: Chapter 3, section 3.4
Run: python ch03/solutions/alternate.py work/try03/result.txt
"""
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text())
assert data["action"] == "alternate"
assert data["rows"] == ["reader/morning lookup P12 missing",
                        "saved last_seen=P12 missing",
                        "reader/morning recall P12 missing"]
print("The missing lookup left a named observation.")
