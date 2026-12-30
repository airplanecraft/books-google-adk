"""Read R1 evidence; run from the packet folder after Section 18.4.
Book: Chapter 18, section 18.4
Run: python ch18/solutions/gate.py work/try18/history
"""
import json
from pathlib import Path
import sys

wanted = {"stale": (True, False), "reverse": (False, True)}
matched = set()
for path in Path(sys.argv[1]).glob("*.txt"):
    if path.read_text().strip() == "incomplete":
        continue
    attempt = json.loads(path.read_text())
    action, rows = attempt["action"], attempt["rows"]
    if action in wanted and rows[0].startswith("request R1 packet P7 "):
        scores = [line for line in rows if line.startswith("exact ")]
        filings = [line for line in rows if line.startswith("filed R1 ")]
        if (len(scores) != 1 or scores[0] not in ("exact 0.0", "exact 1.0")
                or len(filings) != 1 or filings[0] not in ("filed R1 rows=0", "filed R1 rows=1")):
            raise ValueError(f"{path.name}: need one exact score and one R1 filing count")
        observed = (scores[0] == "exact 1.0", filings[0] == "filed R1 rows=1")
        if observed == wanted[action]:
            matched.add(action)
            print(action, path.name, "score permits / business permits", observed)
assert matched == set(wanted), "Need evidence of both mistakes."
