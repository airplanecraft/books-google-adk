"""Apply a shelf selection before reading a label.
Book: Chapter 6, section 6.4
Run: python ch06/solutions/labels.py
"""
def label(selected, requested, reads):
    if selected != requested:
        return {"status": "denied"}
    reads.append(requested)
    names = {"S2": "linen"}
    if requested in names:
        return {"status": "available", "name": names[requested]}
    return {"status": "missing"}


if __name__ == "__main__":
    for selected, requested in [("S1", "S2"), ("S2", "S2"), ("S1", "S1")]:
        reads = []
        print(selected, requested, label(selected, requested, reads), reads)
