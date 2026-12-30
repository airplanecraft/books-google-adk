"""Check the reversed order in a saved attempt.
Book: Chapter 3, section 3.4
Run: python ch03/solutions/reverse.py work/try03/result.txt
"""
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text())
rows = data["rows"]
assert data["action"] == "reverse"
assert rows[3] == "reader/morning recall empty"
assert rows[5].startswith("reader/morning lookup P12 ")
assert rows[-1].startswith("second/morning recall P7 ")
print("The reader changed packets; second retained P7.")
