"""Recover a packet attachment by its review index.
Book: Chapter 8, section 8.2
Run: python lab.py run try08
"""
import asyncio
import json
from pathlib import Path

from google.adk.artifacts import InMemoryArtifactService
from google.genai import types


# region: save
async def file_packet(service, scope, packet):
    index = {}
    rows = []
    for entry in packet:
        revision = entry["revision"]
        part = types.Part(text=entry["text"])
        version = await service.save_artifact(
            **scope, artifact=part)
        index[revision] = version
        rows.append(f"filed r{revision} -> v{version}")
    return index, rows
# endregion


# region: read
async def inspect(service, scope, version):
    part = await service.load_artifact(
        **scope, version=version)
    return "absent" if part is None else part.text
# endregion


async def collect(action):
    packet = json.loads(Path("packet.json").read_text())
    scope = dict(app_name="desk", user_id="blue",
                 session_id="P7", filename="slip.txt")
    service = InMemoryArtifactService()
    index, rows = await file_packet(service, scope, packet)
    requested = packet[0]["revision"]
    version = index[requested]
    if action == "guess":
        version = requested
    if action in {"demo", "baseline", "guess"}:
        text = await inspect(service, scope, version)
        rows.append(f"review r{requested} v{version}: {text}")
        latest = await service.load_artifact(**scope)
        rows.append(f"latest: {latest.text}")
    elif action == "controls":
        # region: controls
        other = {**scope, "user_id": "red"}
        foreign = await inspect(service, other, version)
        fresh = InMemoryArtifactService()
        blank = await inspect(fresh, scope, version)
        control = await inspect(service, scope, version)
        # endregion
        rows += [f"original service, red: {foreign}",
                 f"fresh service, blue: {blank}",
                 f"original service, blue: {control}"]
    else:
        raise ValueError(f"Unknown action {action!r}")
    return rows


def execute(action: str) -> list[str]:
    return asyncio.run(collect(action))
