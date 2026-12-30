"""Check the supplied exercise contract independently of the scoring code.
Book: Chapter 18, section 18.4
Run: python lab.py check try18
"""
def verify(action, rows, folder):
    first = ('call lookup code=P7', 'reply lookup {"found": true}')
    second = ('call inspect_seal code=P7', 'reply inspect_seal {"intact": true}')
    cases = {
        "baseline": ([first, second], 2, 1, 1),
        "stale": ([first, second], 1, 1, 0),
        "reverse": ([second, first], 2, 0, 1),
        "wrong-name": ([second, second], 2, 0, 0),
        "wrong-code": ([('call lookup code=P8', 'reply lookup {"found": false}'), second], 2, 0, 0),
    }
    if action not in cases:
        return False
    pairs, approval, score, count = cases[action]
    expected = [f"request R1 packet P7 revision 2 approval {approval}"]
    expected.extend(call for call, reply in pairs)
    expected.extend(reply for call, reply in pairs)
    return rows == expected + [f"exact {score}.0", f"filed R1 rows={count}"]
