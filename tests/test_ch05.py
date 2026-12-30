"""Run the reference solutions and compare their results.
Book: Chapter 5, section 5.4
Run: python tests/test_ch05.py
"""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
for solution, evidence in [
    ("ch05/solutions/retry.py", ["inventory offline", "Observed events:", '"quantity": 4']),
    ("ch05/solutions/balance.py", ["'cents': 0", "'missing'", "'unavailable'"]),
]:
    result = subprocess.run([sys.executable, solution], cwd=root,
                            capture_output=True, text=True, check=True)
    assert all(item in result.stdout for item in evidence)
