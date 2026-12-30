"""Exercise the evidence boundaries and the independent checker.
Book: Chapter 7, section 7.4
Run: python tests/test_07.py
"""
import contextlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

lesson = Path(__file__).resolve().parents[1] / "ch07"
sys.path.insert(0, str(lesson))
from start import Claim, compare, execute
from verify import verify
from pydantic import ValidationError


class EvidenceTests(unittest.TestCase):
    def test_solutions(self):
        for path, expected in [("ch07/solutions/packets.py", "units decision=different-packets"),
                               ("ch07/solutions/instructions.py", "conflict")]:
            result = subprocess.check_output([sys.executable, path], cwd=lesson.parent, text=True)
            self.assertIn(expected, result)
            if path.endswith("packets.py"):
                self.assertIn("original B@10 | P7 slip B: 12 units", result)
                self.assertIn("original B@11 | P8 slip B: 12 units", result)

    def test_counts(self):
        for invalid in ("0", False, -1, 2.5):
            with self.assertRaises(ValidationError):
                Claim(packet="P7", units=invalid)
        self.assertEqual(Claim(packet="P7", units=0).units, 0)
        self.assertEqual(compare(None, None), "incomplete")

    def test_receipts(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
            slips = json.loads((lesson / "slips.json").read_text())
            for sentence, decision in [("P7 slip B: 10 units", "conflict"),
                                       ("P7 slip B: 12 units", "agree"),
                                       ("P8 slip B: 12 units", "different-packets")]:
                slips[1]["text"] = sentence
                Path("slips.json").write_text(json.dumps(slips))
                rows = execute("baseline")
                self.assertEqual(rows[-1], "units decision=" + decision)
                self.assertTrue(verify("baseline", rows, Path(tmp)))
                self.assertFalse(verify("baseline", rows[:-1], Path(tmp)))


if __name__ == "__main__":
    unittest.main()
