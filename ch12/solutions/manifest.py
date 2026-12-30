"""Select fresh evidence for a three-source manifest.
Book: Chapter 12, section 12.4
Run: python ch12/solutions/manifest.py
"""


def remaining(sources, saved, revision):
    return [name for name in sources
            if name not in saved or saved[name][0] != revision
            or saved[name][1] == "timeout"]


sources = ("label", "scale", "seal")
saved = {"label": (3, "X"), "scale": (3, "timeout"), "seal": (3, "missing")}
for revision in (3, 4):
    print(revision, *remaining(sources, saved, revision))
