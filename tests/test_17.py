"""Run the offline chapter 17 exercises and reject report tampering.
Book: Chapter 17, section 17.4
Run: python tests/test_17.py
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path
from runpy import run_path
chapter = Path(__file__).resolve().parents[1] / "ch17"
sys.path.insert(0,str(chapter))
execute = run_path(str(chapter/"start.py"))["execute"]
verify = run_path(str(chapter/"verify.py"))["verify"]
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    shutil.copy(chapter/"case.json", folder)
    from contextlib import chdir
    with chdir(folder):
        for action in ("baseline","stale","force","block","gap","error"):
            rows = execute(action)
            assert verify(action, rows, folder) == (action not in {"force","block"})
            assert not verify(action, rows[:-1], folder)
        import json
        private = json.loads((folder/"private.json").read_text())
        private[-1]["detail"] = "unexpected"
        (folder/"private.json").write_text(json.dumps(private))
        assert not verify("error", rows, folder)
        assert verify("baseline", execute("baseline"), folder)
        for filename in ("ch17/solutions/absence.py","ch17/solutions/error_copy.py"):
            run_path(str(chapter.parent/filename),run_name="__main__")
print("Chapter 17 checks passed.")
