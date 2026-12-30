"""Run both chapter exercises without a model.
Book: Chapter 14, section 14.4
Run: python tests/test_14.py
"""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
for name in ("ch14/solutions/current.py", "ch14/solutions/estimate.py"):
    subprocess.run([sys.executable, name], cwd=root, check=True)
