"""Check a submission on additional anonymous receiving histories.
Book: Chapter 20, section 20.4
Run: python ch20/assess.py work/try20/task.py
"""
import runpy
import sys


def assess(task):
    units, reconcile = task["units"], task["reconcile"]
    order = dict(id="PO-Q", revision=8, product="cup", ordered=12, rates={"cup":4, "cap":6})
    box = dict(kind="arrive", batch="T", revision=8, product="cup", count=2, unit="case")
    loose = dict(box, batch="V", count=4, unit="each")
    cancel = dict(kind="withdraw", batch="T", revision=8)
    for name, got, expected in [
        ("equal quantities", units(box, order), units(dict(box, unit="each", count=8), order)),
        ("case evidence", units(box, order), 8),
        ("wrong item", units(dict(box, product="cap"), order), None),
        ("missing rate", units(box, dict(order, rates={})), None),
        ("valid split", reconcile(order, [loose, box]), ("complete", 12)),
        ("replayed", reconcile(order, [box, loose, box]), ("complete", 12)),
        ("early cancellation", reconcile(order, [cancel, loose, box]), ("open", 4)),
        ("old revision", reconcile(order, [dict(box, revision=7), loose]), ("open", 4)),
        ("competing copies", reconcile(order, [box, dict(box,count=3)]), ("review", None)),
    ]:
        if got != expected:
            raise SystemExit("Mismatch in " + name)
    print("Verified nine receiving checks")


if __name__ == "__main__":
    assess(runpy.run_path(sys.argv[1]))
