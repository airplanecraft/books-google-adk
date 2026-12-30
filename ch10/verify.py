"""Check evidence against the archived cases.
Book: Chapter 10, section 10.4
Run: python lab.py check try10
"""


def verify(action, rows, folder):
    stock = [
        ('P7', '{"quantity":0,"status":"available"}'),
        ('P8', '{"status":"missing"}'),
        ('P9', '{"status":"unavailable"}'),
    ]
    calls = [f'{case} | lookup {{"code":"{case}"}} | {reply} | intake'
             for case, reply in stock]
    consult = 'consult | desk {"request":"P7 revision=1 form=A invoice=B"} | {"result":"conflict"} | intake'
    transfer = 'transfer | transfer_to_agent {"agent_name":"desk"} | {"result":null} | desk'
    if action == "baseline":
        return rows == [
            '04 | P07 | intake | received P07', '04 | P8 | intake | received P8',
            *['05 | ' + item for item in calls],
            *[f'06 | {v} | {{"case":"P7","revision":2,"value":"{v}"}} | revision type=int'
              for v in ('A', 'B')], '07 | ' + consult, '07 | ' + transfer]
    if action == "compare":
        expected = []
        for call, (case, reply) in zip(calls, stock):
            expected.extend(["archive " + call,
                             f"local {case} | lookup code='{case}' | {reply} | reader checked"])
        return rows == expected
    if action == "blind":
        return rows == ["final words only | conflict"] * 2
    if action in ("routes", "cut"):
        return rows == [consult + " | conflict", transfer + " | conflict"]
    return False
