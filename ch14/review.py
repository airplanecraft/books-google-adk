"""Reopen one case and deliver its frozen reply.
Book: Chapter 14, section 14.3
Run: python lab.py run try14 --action inspect
"""
from pathlib import Path
from google.adk import Runner, Workflow
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types
from records import calls, digest, evidence, identity, load, review, save, submit


async def step(action):
    first = action in ("baseline", "start", "demo")
    db = Path("other.db" if action == "wrong-db" else "session.sqlite")
    if not first and not db.is_file():
        return ["stop: database absent"]
    store = SqliteSessionService(db_path=str(db))
    runner = Runner(app_name="desk", session_service=store,
                    node=Workflow(name="desk", edges=[("START", review)]))
    try:
        if first:
            if Path("current.json").exists():
                raise ValueError("Workspace already initialized. Inspect it or start anew.")
            save("current.json", 7)
        rev = load("current.json")
        case = f"case-{rev}" if action == "request" or first else load("active.json")
        ident = identity(case)
        session = await store.get_session(**ident)
        if first or action == "request":
            if session:
                return [f"{case}: request exists"]
            index = load("index.json") if Path("index.json").exists() else {}
            version = len(index)
            path = Path("evidence") / f"v{version}.txt"
            path.parent.mkdir(exist_ok=True)
            with path.open("xb") as f:
                f.write(f"device report for revision {rev}\n".encode())
            index[case] = dict(revision=rev, version=version, digest=digest(path))
            save("index.json", index)
            await store.create_session(**ident, state={"submitted": rev})
            await submit(runner, case, types.Part(text="review"))
            saved = await store.get_session(**ident)
            call, = calls(saved)
            save(f"reply-{case}.json", dict(case=case, id=call.id, name=call.name,
                                          revision=rev, choice="accept"))
            save("active.json", case)
            return [f"{case}: pending", f"original v{version} indexed"]
        if not session:
            return ["stop: session absent"]
        if action == "revise":
            save("current.json", rev + 1)
            return [f"current revision {rev + 1}"]
        if session.state.get("status"):
            return [f'{case}: already {session.state["status"]}']
        if len(calls(session)) != 1:
            return [f"{case}: stop, expected one pending call"]
        ref = load("index.json")[case]
        if ref["revision"] != session.state["submitted"]:
            return [f"{case}: pending, revision mismatch"]
        result = evidence(ref)
        if result != "verified" or action == "inspect":
            return [f"{case}: pending, original {result}"]
        if action not in ("answer", "old-reply"):
            raise ValueError("Unknown action")
        reply = load("reply-case-7.json" if action == "old-reply" else f"reply-{case}.json")
        call, = calls(session)
        # region: match
        if (reply["case"], reply["revision"], reply["id"], reply["name"]) != (
            case, ref["revision"], call.id, call.name
        ) or reply["choice"] != "accept":
            return [f"{case}: pending, reply mismatch"]
        response = types.FunctionResponse(
            id=reply["id"], name=reply["name"],
            response={"result": reply["choice"]})
        # endregion
        await submit(runner, case, types.Part(function_response=response))
        saved = await store.get_session(**ident)
        return [f'{case}: {saved.state["status"]}']
    finally:
        await runner.close()
        await store.close()
