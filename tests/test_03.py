"""Exercise the two changed conditions and reject a wrong recall.
Book: Chapter 3, section 3.4
Run: python tests/test_03.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as directory:
    code = Path(directory) / "code"
    shutil.copytree(root, code, ignore=shutil.ignore_patterns(".venv", "work", "__pycache__"))
    def run(*args, ok=True):
        result = subprocess.run([sys.executable, *args], cwd=code, text=True,
                                capture_output=True)
        assert (result.returncode == 0) == ok, (args, result.stderr)
        return result
    for action, solution in (("reverse", "ch03/solutions/reverse.py"),
                             ("alternate", "ch03/solutions/alternate.py")):
        run("lab.py", "start", "03", "--work", action)
        folder = code / "work" / action
        if action == "alternate":
            (folder / "register.json").write_text('{"P7":"filed"}')
        run("lab.py", "run", action, "--action", action)
        run("lab.py", "check", action)
        report = folder / "result.txt"
        run(solution, str(report))
        data = json.loads(report.read_text())
        data["rows"][-1] = "reader/morning recall empty"
        report.write_text(json.dumps(data))
        assert "Mismatch" in run("lab.py", "check", action, ok=False).stderr
        run("lab.py", "run", action, "--action", action)
        run("lab.py", "check", action)
        print(action, "solution passed; incorrect recall rejected; rerun verified")
