"""Read one synthetic source from a case file.
Book: Chapter 8, section 8.1
Run: python lab.py demo try08
"""


class SourceDown(Exception):
    """The requested source could not finish its read."""


def revision(code: str) -> int:
    return 1 if code == "P8" else 2


def read(code: str, source: str, offline: str) -> dict | None:
    if source == offline:
        raise SourceDown(source)
    current = revision(code)
    if code not in {"P7", "P8", "P9", "P10"}:
        return None
    if code == "P10" and source == "form":
        return None
    version = 1 if code == "P9" and source == "form" else current
    value = "B" if code == "P8" and source == "invoice" else "A"
    return {"case": code, "source": source, "revision": version,
            "raw": f"Device {value}", "value": value}
