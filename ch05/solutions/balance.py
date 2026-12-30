"""Read an account that may have no outstanding balance.
Book: Chapter 5, section 5.4
Run: python ch05/solutions/balance.py
"""


class LedgerOffline(Exception):
    pass


def balance(account: str) -> dict:
    """Return the recorded balance in cents."""
    if account == "C3":
        raise LedgerOffline()
    records = {"C1": 0}
    if account in records:
        return {"status": "available", "cents": records[account]}
    return {"status": "missing"}


def lookup(account: str) -> dict:
    try:
        return balance(account)
    except LedgerOffline:
        return {"status": "unavailable"}


if __name__ == "__main__":
    for account in ["C1", "C2", "C3"]:
        print(account, lookup(account))
