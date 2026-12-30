"""Exercise the offline audit's negative controls.
Book: Chapter 10, section 10.4
Run: python tests/test_10.py
"""
import contextlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

lesson = Path(__file__).resolve().parents[1] / "ch10"
sys.path.insert(0, str(lesson))
from start import execute
from verify import verify


class AuditTests(unittest.TestCase):
    def test_field_evidence(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
            original = lesson / "observations.json"
            path = Path("observations.json")
            shutil.copy(original, path)
            for action in ("baseline", "routes", "blind", "compare"):
                self.assertTrue(verify(action, execute(action), Path(tmp)))
            self.assertFalse(verify("cut", execute("cut"), Path(tmp)))
            self.assertEqual(path.read_bytes(), original.read_bytes())
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            for row in rows:
                row["passed"] = False
            path.write_text("\n".join(map(json.dumps, rows)))
            self.assertTrue(verify("baseline", execute("baseline"), Path(tmp)))
            rows[3]["calls"][0][1]["code"] = "P7"
            path.write_text("\n".join(map(json.dumps, rows)))
            self.assertFalse(verify("baseline", execute("baseline"), Path(tmp)))

    def test_solutions(self):
        for script in ("ch10/solutions/argument.py", "ch10/solutions/revision.py"):
            result = subprocess.check_output([sys.executable, lesson.parent / script], text=True)
            self.assertTrue(result.strip().endswith("supported: False"))


if __name__ == "__main__":
    unittest.main()
