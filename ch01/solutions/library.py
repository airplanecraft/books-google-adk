"""Keep presence separate from availability.
Book: Chapter 1, section 1.4
Run: python ch01/solutions/library.py
"""
books = {"B4": "out", "B6": "in"}


def available(code: str) -> bool:
    return code in books and books[code] == "in"


assert not available("B4") and available("B6") and not available("B8")
print("B4 out, B6 in, B8 absent")
