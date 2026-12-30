"""Run the exercise in an existing chapter 12 workspace.
Book: Chapter 12, section 12.4
Run: python ch12/solutions/absence.py try12
"""
import subprocess
import sys
from pathlib import Path

name = sys.argv[1]
def run(*args):
    subprocess.run([sys.executable, *args], check=True)
def change(case):
    run("ch12/solutions/change.py", str(Path("work") / name), case)
def check(action):
    run("lab.py", "run", name, "--action", action)
    run("lab.py", "check", name)
change("absent")
check("baseline")
check("timeout")
change("repair")
check("baseline")
