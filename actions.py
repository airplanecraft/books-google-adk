"""Run or verify a chapter action in its own workspace.
Book: Chapter 5, section 5.1
Run: python lab.py run try05
"""
import runpy
import sys
import tempfile
from pathlib import Path


def run_action(args, folder, lesson, report, seed):
    import contextlib
    import json
    if args.command == "check":
        if not report.exists():
            sys.exit("No completed run. Run your task first.")
        try:
            data = json.loads(report.read_text())
            if (not isinstance(data, dict) or not isinstance(data.get("action"), str)
                    or not isinstance(data.get("rows"), list)
                    or not all(isinstance(x, str) for x in data["rows"])):
                raise ValueError
        except ValueError:
            sys.exit("Invalid result. Run your task again.")
        verify = runpy.run_path(str(lesson / "verify.py"))["verify"]
        if not verify(data["action"], data["rows"], folder):
            sys.exit("Mismatch. Inspect your result and rerun.")
        print("Verified", data["action"])
        sys.exit()
    demo = args.command == "demo"
    with contextlib.ExitStack() as stack:
        if demo:
            target = Path(stack.enter_context(tempfile.TemporaryDirectory()))
            seed(lesson, target)
            source = lesson / "start.py"
        else:
            target = folder
            source = folder / "task.py"
            report.unlink(missing_ok=True)
            history = folder / "history"
            history.mkdir(exist_ok=True)
            number = len(list(history.glob("*.txt"))) + 1
            attempt = history / f"{number}.txt"
            with attempt.open("x") as f:
                f.write("incomplete\n")
            print("attempt", number, flush=True)
        if args.code is not None:
            sys.exit("Use --action for this chapter.")
        action = "demo" if demo else (args.action or "baseline")
        stack.enter_context(contextlib.chdir(target))
        rows = runpy.run_path(str(source))["execute"](action)
        if not isinstance(rows, list) or not rows or not all(isinstance(x,str) for x in rows):
            sys.exit("Expected a nonempty list of result lines.")
        for line in rows:
            print(line)
        if not demo:
            text = json.dumps(dict(action=action, rows=rows), indent=2) + "\n"
            report.write_text(text)
            attempt.write_text(text)
    sys.exit()
