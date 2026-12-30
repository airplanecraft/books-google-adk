"""Compare real ADK events with fixed expectations for Chapters 4 through 7.
Book: Chapter 7, section 7.4
Run: python -m live.run
"""
import argparse
import asyncio
import json
import logging
import sys
from pathlib import Path

from google.adk import Runner
from google.adk.agents.run_config import RunConfig
from google.adk.sessions import InMemorySessionService
from google.genai import types

from live.gateway import gateway
from live.tasks import CASES, Reading, packet, task


def check(chapter, case, calls, replies, author, text):
    if chapter == "04":
        return not calls and author == "intake" and text == f"received {case}"
    if chapter == "05":
        expected = {"P7": ({"status":"available", "quantity":0}, "available 0"),
                    "P8": ({"status":"missing"}, "missing"),
                    "P9": ({"status":"unavailable"}, "unavailable")}
        result, answer = expected[case]
        return (calls == [("lookup", {"code": case})] and replies == [result]
                and author == "intake" and text == answer)
    if chapter == "06":
        try:
            row = Reading.model_validate_json(text, extra="forbid")
        except ValueError:
            return False
        return (not calls and author == "intake" and
                row.model_dump() == {"case": "P7", "revision": 2, "value": case})
    if case == "consult":
        return (calls == [("desk", {"request":packet("P7")})]
                and replies == [{"result":"conflict"}] and author == "intake" and text == "conflict")
    return (calls == [("transfer_to_agent", {"agent_name":"desk"})]
            and author == "desk" and text == "conflict")


async def observe(chapter, case, model):
    agent, prompt = task(chapter, case, model)
    store = InMemorySessionService()
    runner = Runner(node=agent, app_name="live_lab", session_service=store)
    calls, replies, author, text = [], [], "", ""
    try:
        session = await store.create_session(app_name="live_lab", user_id="reader")
        message = types.Content(role="user", parts=[types.Part(text=prompt)])
        async for event in runner.run_async(user_id="reader", session_id=session.id,
                                             new_message=message, run_config=RunConfig(max_llm_calls=4)):
            calls.extend((item.name, item.args) for item in event.get_function_calls())
            replies.extend(item.response for item in event.get_function_responses())
            if event.is_final_response() and event.content:
                author = event.author
                text = "".join(p.text or "" for p in event.content.parts or [] if not p.thought).strip()
    finally:
        await runner.close()
    return dict(chapter=chapter, case=case, calls=calls, replies=replies, author=author,
                text=text, passed=check(chapter, case, calls, replies, author, text))


async def main(args):
    passed = True
    for chapter in ([args.chapter] if args.chapter else CASES):
        model = gateway("live-ch"+chapter, args.env_file, Path("work/live/usage.db"))
        for case in CASES[chapter]:
            row = await asyncio.wait_for(observe(chapter, case, model), timeout=60)
            print(json.dumps(row), flush=True)
            passed = passed and row["passed"]
    return 0 if passed else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--chapter", choices=CASES)
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    args = parser.parse_args()
    if not args.live:
        print("No requests. Add --live to send the fictional cases to Gemini. Charges may apply.")
        sys.exit(0)
    logging.disable(logging.CRITICAL)
    try:
        sys.exit(asyncio.run(main(args)))
    except Exception as error:
        code = getattr(error, "code", None)
        print("Stopped:", type(error).__name__, code if isinstance(code, int) else "",
              "Check .env, connectivity, project access and work/live/usage.db.", file=sys.stderr)
        sys.exit(2)
