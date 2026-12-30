"""Compare the saved evidence and read log to the requested packet.
Book: Chapter 15, section 15.4
Run: python lab.py check try15
"""
import json


def verify(action, rows, folder):
    if action not in {"baseline", "recover", "transient", "cancel"}:
        return False
    cfg = json.loads((folder / "settings.json").read_text())
    path = folder / "reads.json"
    if not path.exists():
        return False
    before_path = folder / "before.json"
    if not before_path.exists():
        return False
    before = json.loads(before_path.read_text())
    evidence = json.loads(path.read_text())
    identity = [cfg[k] for k in ("request", "packet", "revision")]
    expected = [f"{identity[0]} {identity[1]} revision {identity[2]}"]
    statuses = []
    for slot in ("A", "B"):
        record = evidence.get(slot, {})
        if record.get("identity") != identity + [slot]:
            return False
        completed = record.get("status") == "completed"
        if completed and record.get("count") != 12:
            return False
        previous = before.get(slot, {})
        if previous.get("identity") == identity + [slot] and previous.get("status") == "completed":
            if previous != record:
                return False
            expected.append(f"{slot} reused 12")
            status = "completed"
        elif slot == "B" and action == "cancel":
            expected.append("B local task cancelled")
            status = "cancelled"
        else:
            failures = 0
            if slot == "B":
                if action == "baseline":
                    failures = cfg["limit"]
                if action == "transient":
                    failures = 1
            for n in range(1, failures + 1):
                expected.append(f"{slot} read {n} timeout")
            status = "unknown" if failures == cfg["limit"] else "completed"
            if status == "completed":
                expected.append(f"{slot} read {failures + 1} completed 12")
        if record.get("status") != status or (not completed and "count" in record):
            return False
        statuses.append(f"{slot} status {status}")
    return rows == expected + statuses
