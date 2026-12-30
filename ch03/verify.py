"""Check reads against the workspace register and the intended addresses.
Book: Chapter 3, section 3.4
Run: python lab.py check try03
"""
import json


def verify(action, rows, folder):
    if action not in {"baseline", "new", "isolate", "restart", "reverse", "alternate"}:
        return False
    register = json.loads((folder / "register.json").read_text())
    first, other = ("second", "reader") if action == "reverse" else ("reader", "second")
    code = "P12" if action == "alternate" else "P7"
    value = f"{code} {register.get(code, 'missing')}"
    owner = first + "/morning"
    peer = other + "/morning"
    expected = [f"{owner} lookup {value}", f"saved last_seen={value}",
                f"{owner} recall {value}"]
    if action == "new":
        expected.append(f"{first}/afternoon recall empty")
    if action in {"isolate", "reverse"}:
        alternate = register.get("P12", "missing")
        expected.extend([f"{peer} recall empty", f"{peer} lookup {value}",
                         f"{peer} lookup P12 {alternate}", f"{owner} recall {value}"])
    if action == "restart":
        expected.extend(["fresh service: session absent",
                         f"{owner} recall empty", f"{owner} lookup {value}"])
    return rows == expected
