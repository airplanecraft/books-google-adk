"""Exercise both local access solutions.
Book: Chapter 6, section 6.4
Run: python tests/test_solutions06.py
"""
import subprocess
import sys
from pathlib import Path

solutions = Path(__file__).resolve().parents[1]


def test_solutions06():
    for name, markers in [("ch06/solutions/pair.py", ['selected=P7 requested=P8\ncall lookup code=\'P8\'\nresult lookup {"status": "denied"}\ncounts calls=1 body=0 reads=0', 'selected=P8 requested=P8\ncall lookup code=\'P8\'\nresult lookup {"status": "missing"}\ncounts calls=1 body=1 reads=1' ]),
                          ("ch06/solutions/labels.py", ["'denied'} []", "'linen'} ['S2']", "'missing'} ['S1']"])]:
        output = subprocess.check_output([sys.executable, str(solutions / name)], text=True)
        assert all(marker in output for marker in markers)


if __name__ == "__main__":
    test_solutions06()
