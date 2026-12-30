"""Choose a delivery bay using two independently signed-off readings.
Book: Chapter 9, section 9.4
Run: python ch09/solutions/dispatch.py
"""
def decide(rows, batch):
    current = [row for row in rows if row[0] == batch]
    if sorted(row[1] for row in current) != ["label", "manifest"]:
        return "request evidence"
    return "inspect" if len({row[2] for row in current}) > 1 else "assign bay"


if __name__ == "__main__":
    label = ("B4", "label", "north")
    manifest = ("B4", "manifest", "south")
    previous = ("B3", "manifest", "north")
    for rows, expected in (([label, previous], "request evidence"),
                           ([manifest, label], "inspect"),
                           ([label, ("B4", "manifest", "north")], "assign bay")):
        assert decide(rows, "B4") == decide(rows[::-1], "B4") == expected
        print(expected)
