"""Exercise both routing solutions and reject plausible but wrong authors.
Book: Chapter 9, section 9.4
Run: python tests/test_09.py
"""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

chapter = Path(__file__).resolve().parents[1] / "ch09"
sys.path.insert(0, str(chapter))
from verify import verify

with TemporaryDirectory() as tmp:
    folder = Path(tmp)
    packet = {"packet": "P12", "revision": 8, "form": "C", "invoice": "D", "contact": "office"}
    (folder / "packet.json").write_text(json.dumps(packet))
    for case, lines in [("ch09/solutions/matching.py", ['call intake transfer_to_agent {"agent_name": "desk"}',
                          'call intake desk {"request": "P12 revision=9 form=C invoice=D"}',
                          "input revision=9 contact=nightshift"]),
                        ("ch09/solutions/outage.py", ['call intake transfer_to_agent {"agent_name": "desk"}',
                          'result transfer_to_agent {"result": null}', "same prefix: True",
                          "receipt alone: final author unknown", "complete success: final desk conflict",
                          "complete interruption: final absent"])]:
        completed = subprocess.run([sys.executable, chapter.parent / case, folder],
                                   capture_output=True, text=True, check=True)
        assert completed.stdout.splitlines() == lines
    rows = ['call intake transfer_to_agent {"agent_name": "desk"}',
            'result transfer_to_agent {"result": null}', 'final intake conflict']
    assert not verify("transfer", rows, folder)
print("Chapter 9 solutions and author rejection passed.")
