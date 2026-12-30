"""Evaluate the tool route for one synthetic packet.
Book: Chapter 18, section 18.2
Run: python lab.py run try18
"""
import asyncio
import json
import sqlite3
from pathlib import Path

from google.adk.evaluation.eval_case import IntermediateData, Invocation
from google.adk.evaluation.trajectory_evaluator import TrajectoryEvaluator
from google.genai import types

from engine import collect

# region: sample
def sample(message, calls):
    return Invocation(invocation_id="R1", user_content=message,
                      intermediate_data=IntermediateData(tool_uses=calls))
# endregion


def execute(action: str) -> list[str]:
    case = json.loads(Path("case.json").read_text())
    expected_steps = case["expected"]
    steps = [("lookup", "P7"), ("inspect_seal", "P7")]
    approval = case["approval"]
    if action == "wrong-name":
        steps[0] = ("inspect_seal", "P7")
    elif action == "wrong-code":
        steps[0] = ("lookup", "P8")
    elif action == "reverse":
        steps.reverse()
    elif action == "stale":
        approval -= 1
    elif action not in ("demo", "baseline"):
        raise ValueError("Unknown action: " + action)
    message = types.Content(role="user", parts=[types.Part(text="Review P7")])
    calls, replies = asyncio.run(collect(steps, message))
    # region: evaluate
    reference = [types.FunctionCall(name=name, args={"code": code})
                 for name, code in expected_steps]
    evaluator = TrajectoryEvaluator(threshold=1.0)
    result = evaluator.evaluate_invocations(
        [sample(message, calls)], [sample(message, reference)])
    # endregion
    rows = [f"request R1 packet P7 revision {case['revision']} approval {approval}"]
    for call in calls:
        rows.append(f"call {call.name} code={call.args['code']}")
    for reply in replies:
        rows.append(f"reply {reply.name} {json.dumps(reply.response, sort_keys=True)}")
    rows.append(f"exact {result.overall_score}")
    evidence = {reply.name: reply.response for reply in replies}
    valid = (evidence.get("lookup", {}).get("found") is True
             and evidence.get("inspect_seal", {}).get("intact") is True
             and approval == case["revision"])
    # Each attempt is a separate experiment.
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE filed (request TEXT PRIMARY KEY)")
        if valid:
            db.execute("INSERT INTO filed VALUES (?)", ("R1",))
        count, = db.execute("SELECT count(*) FROM filed WHERE request=?", ("R1",)).fetchone()
    finally:
        db.close()
    return rows + [f"filed R1 rows={count}"]
