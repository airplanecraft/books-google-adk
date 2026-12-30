"""Test redaction after a diagnostic moves into a nested field.
Book: Chapter 17, section 17.4
Run: python ch17/solutions/error_copy.py
"""
import json

event = {"request":"R9","stage":"error","context":{"detail":"SYNTHETIC-MINT"}}
public = {key:event[key] for key in ("request","stage")}
wrong = {key:value for key,value in event.items() if key != "detail"}
assert public == {"request":"R9","stage":"error"}
assert "SYNTHETIC-MINT" not in json.dumps(public)
assert "SYNTHETIC-MINT" in json.dumps(wrong)
print("Public fields verified. Nested marker caught in the alternative.")
