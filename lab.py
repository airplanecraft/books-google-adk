"""Prepare and check local ADK exercises.
Book: Chapter 1, section 1.2
Run: python lab.py doctor
"""
import argparse
import importlib.metadata
import re
import runpy
import shutil
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("command", choices=["doctor", "start", "demo", "run", "check"])
parser.add_argument("target", nargs="?")
parser.add_argument("--work")
parser.add_argument("--code")
parser.add_argument("--action")
args = parser.parse_args()
if args.action and args.command != "run":
    parser.error("Use --action only with run.")

def seed(lesson, folder):
    for src in lesson.glob("*.json"):
        shutil.copy(src, folder / src.name)

if args.command == "doctor":
    if sys.version_info[:2] != (3, 12):
        sys.exit("Use Python 3.12 in .venv.")
    if importlib.metadata.version("google-adk") != "2.17.1":
        sys.exit("Install requirements.lock in .venv.")
    from google.adk import Runner, Workflow
    with tempfile.TemporaryDirectory(dir=root):
        print("Python", sys.version.split()[0], "ADK 2.17.1 local writable")
    sys.exit()

name = args.work if args.command == "start" else args.target
if not name or not re.fullmatch("[a-z][a-z0-9]*", name):
    sys.exit("Choose a name such as try01.")
folder = root / "work" / name
if args.command == "start":
    if not args.target or not re.fullmatch(r"0[1-9]|1[0-6]", args.target):
        sys.exit("Choose a two-digit chapter number.")
    if not (root / ("ch" + args.target) / "start.py").is_file():
        sys.exit("That chapter is not included in this edition.")
    if folder.exists():
        sys.exit("Name in use. Keep your work and choose a new name.")
    folder.mkdir(parents=True)
    (folder / "chapter").write_text(args.target)
    shutil.copy(root / ("ch" + args.target) / "start.py", folder / "task.py")
    seed(root / ("ch" + args.target), folder)
    print("Created", folder.relative_to(root).as_posix())
    sys.exit()

if not (folder / "chapter").is_file():
    sys.exit("Unknown workspace. Run start first.")
chapter = (folder / "chapter").read_text()
if not re.fullmatch(r"0[1-9]|1[0-6]", chapter):
    sys.exit("Invalid chapter. Start a fresh workspace.")
lesson = root / ("ch" + chapter)
sys.path.insert(0, str(lesson))
sys.dont_write_bytecode = True
print(f"work/{name} local v1 ch{chapter}", flush=True)
report = folder / "result.txt"
if args.command == "check":
    if not report.exists():
        sys.exit("No completed run. Run your task first.")
    lines = report.read_text().splitlines()
    if not lines or not re.fullmatch("P[0-9]+", lines[0]):
        sys.exit("Invalid result. Run your task again.")
    code = lines[0]
    if chapter == "01":
        passed = lines[1:] == [f"search code={code} found={code in ('P7', 'P12')}"]
    elif chapter == "02":
        label = "filed" if code in ("P7", "P12") else "missing"
        passed = lines[1:] == [f"report {code} {label}"]
    else:
        grading = runpy.run_path(str(lesson / "check.py"))
        if "verify_workspace" in grading:
            passed = grading["verify_workspace"](code, lines[1:], folder)
        else:
            passed = grading["verify"](code, lines[1:])
    if not passed:
        sys.exit("Mismatch. Inspect the saved rows and rerun your task.")
    print("Verified", code)
    sys.exit()

demo = args.command == "demo"
if not demo:
    report.unlink(missing_ok=True)
code = args.code if args.code is not None else ("P8" if demo and chapter == "02" else "P7")
if not re.fullmatch("P[0-9]+", code):
    sys.exit("Expected P followed by digits.")
source = root / ("ch" + chapter) / "start.py" if demo else folder / "task.py"
try:
    module = runpy.run_path(str(source))
    execute = module["execute"]
    if chapter in {"11", "15"} or module.get("WORKSPACE"):
        if demo:
            with tempfile.TemporaryDirectory() as fresh:
                seed(lesson, Path(fresh))
                rows = execute(code, Path(fresh), "demo")
        else:
            rows = execute(code, folder, args.action or "run")
    elif args.action:
        sys.exit("No actions for this chapter.")
    else:
        rows = execute(code)
except KeyError as error:
    print(f"KeyError: {error}. Check the input fields.")
    sys.exit(1)
if chapter not in ("01", "02"):
    for row in rows:
        print(row)
if not demo:
    report.write_text("\n".join([code, *rows]) + "\n")
