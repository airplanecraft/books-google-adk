"""Check the observed routes and their answer authors.
Book: Chapter 7, section 7.4
Run: python lab.py check try07
"""


def verify(code: str, rows: list[str]) -> bool:
    evidence = f"{code} revision=1 form=A invoice=B"
    return rows == [
        evidence, "route consult", f"call intake desk {evidence}",
        "returned desk device conflict", "answer intake device conflict",
        "route transfer", "call intake transfer_to_agent desk",
        "answer desk device conflict",
    ]
