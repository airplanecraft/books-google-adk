"""Compare the ordered route for shipment S4.
Book: Chapter 18, section 18.4
Run: python ch18/solutions/dispatch.py
"""
reserve = ("reserve", "S4")
label = ("print", "S4")
expected = [reserve, label]
for route, correct in [([reserve, label], True), ([label, reserve], False),
                       ([reserve, label, label], False),
                       ([reserve, ("print", "S5")], False)]:
    assert (route == expected) == correct
    print(route, correct)
# Read the issuance record for S4 and match its reserved tracking number.
