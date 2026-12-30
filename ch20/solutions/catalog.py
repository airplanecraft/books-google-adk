"""Compare per-product rates with a single-rate shortcut.
Book: Chapter 20, section 20.2
Run: python ch20/solutions/catalog.py
"""
from rules import units


def compare():
    order = dict(product="seal", rates={"seal": 4, "pin": 8})
    for product, expected in (("seal", 8), ("pin", 16), ("shim", None)):
        order["product"] = product
        line = dict(product=product, count=2, unit="case")
        converted = units(line, order)
        guessed = 2 * 4
        assert converted == expected
        print(product, converted, guessed)


if __name__ == "__main__":
    compare()
