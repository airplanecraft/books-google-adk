"""Run the decision suite against the reader copy and two faulty policies.
Book: Chapter 14, section 14.4
Run: python ch14/solutions/regression.py
"""
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
lab = runpy.run_path(str(ROOT / "ch14/start.py"))


# region: suite
def failures(decision):
    failed = []
    expected = [("hold", "read hold"),
                ("release", "read compare-revision read-opinion release"),
                ("hold", "read compare-revision hold"),
                ("hold", "read compare-revision read-opinion hold")]
    for item, (outcome, path) in zip(lab["cases"]("P7"), expected, strict=True):
        row = lab["report"](item, decision)
        if row["outcome"] != outcome or row["events"] != path.split():
            failed.append(item["request"])
    return failed
# endregion


def force(outcome):
    def decision(item):
        reason, _, events = lab["decide"](item)
        return reason, outcome, events[:-1] + [outcome]
    return decision


if __name__ == "__main__":
    if len(sys.argv) == 2:
        lab = runpy.run_path(sys.argv[1])
    for name, rule in [("original", lab["decide"]), ("release", force("release")),
                       ("hold", force("hold"))]:
        print(name, failures(rule))
