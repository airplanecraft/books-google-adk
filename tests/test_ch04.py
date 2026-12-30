"""Verify independent input, edit and offline guard in the chapter 4 task.
Book: Chapter 4, section 4.4
Run: python -m unittest discover -s tests -p test_ch04.py
"""
import runpy
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InspectModel(unittest.TestCase):
    def test_instruction_edit(self):
        source = (ROOT / "ch04/start.py").read_text()
        target = runpy.run_path(str(ROOT / "ch04/solutions/change.py"))["INSTRUCTION"]
        verify = runpy.run_path(str(ROOT / "ch04/check.py"))["verify"]
        with tempfile.TemporaryDirectory() as temp:
            task = Path(temp) / "task.py"
            task.write_text(source.replace("Desk: acknowledge the packet.", target))
            execute = runpy.run_path(str(task))["execute"]
            rows = execute("P07")
            self.assertTrue(verify("P07", rows))
            self.assertFalse(verify("P7", rows))
            self.assertFalse(verify("P07", [*rows[:-1], "event intake P07"]))

    def test_missing_double(self):
        build = runpy.run_path(str(ROOT / "ch04/start.py"))["build_agent"]
        with self.assertRaisesRegex(ValueError, "Supply the local"):
            build(None)

    def test_two_inputs(self):
        runpy.run_path(str(ROOT / "ch04/solutions/diagnose.py"))["compare"]()
