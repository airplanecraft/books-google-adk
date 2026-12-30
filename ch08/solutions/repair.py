"""Recover the earlier slip after a business revision changes.
Book: Chapter 8, section 8.3
Run: python ch08/solutions/repair.py
"""
import asyncio
import json
from pathlib import Path

from google.adk.artifacts import InMemoryArtifactService
from google.genai import types


async def main():
    store = InMemoryArtifactService()
    scope = dict(app_name="desk", user_id="blue",
                 session_id="P7", filename="slip.txt")
    index = {}
    packet_file = Path(__file__).resolve().parents[1] / "packet.json"
    slips = json.loads(packet_file.read_text())
    for revision, slip in zip((17, 26), slips, strict=True):
        index[revision] = await store.save_artifact(
            **scope, artifact=types.Part(text=slip["text"]))
        print(f"filed r{revision} -> v{index[revision]}")
    part = await store.load_artifact(**scope, version=index[17])
    print(f"review r17 v{index[17]}: {part.text}")


if __name__ == "__main__":
    asyncio.run(main())
