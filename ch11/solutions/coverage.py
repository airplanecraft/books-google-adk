"""Probe ordered rules for a third source with two agreeing inputs.
Book: Chapter 11, section 11.4
Run: python ch11/solutions/coverage.py fixed
"""
import argparse

# region: rules
def candidates(state: str, mode: str) -> list[str]:
    rules = [
        ("ready", state == "equal"),
        ("conflict", state == "different"),
        ("request_evidence", state == "absent"),
        ("investigate", state == "fault"),
    ]
    if mode in ("broad-first", "broad-last"):
        rules[2] = ("request_evidence", state != "equal")
        if mode == "broad-first":
            rules.insert(0, rules.pop(2))
        else:
            rules.append(rules.pop(2))
    if mode == "gap":
        rules.pop()
    return [name for name, matches in rules if matches]
# endregion


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["broad-first", "broad-last", "gap", "fixed"])
    mode = parser.parse_args().mode
    for state in ("equal", "different", "absent", "fault"):
        hits = candidates(state, mode)
        print(state, "matches=" + (",".join(hits) or "none"),
              "first=" + (hits[0] if hits else "none"))
