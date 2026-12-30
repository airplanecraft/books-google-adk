"""Check route, returned value and final authorship against the packet.
Book: Chapter 9, section 9.4
Run: python lab.py check try09
"""
import json


def verify(action, rows, folder) -> bool:
    packet = json.loads((folder / "packet.json").read_text())
    text = "match" if packet["form"] == packet["invoice"] else "conflict"
    request = "{packet} revision={revision} form={form} invoice={invoice}".format(**packet)
    if action in ("baseline", "consult-closed"):
        expected = [f"call intake desk {json.dumps({'request': request})}"]
        if action == "baseline":
            expected += [f'result desk {json.dumps({"result": text})}', f"final intake {text}"]
    elif action in ("transfer", "closed"):
        expected = ['call intake transfer_to_agent {"agent_name": "desk"}',
                    'result transfer_to_agent {"result": null}']
        if action == "transfer":
            expected.append(f"final desk {text}")
    else:
        return False
    if action in ("closed", "consult-closed"):
        expected += ["interrupted: desk unavailable", "final absent"]
    return rows == expected
