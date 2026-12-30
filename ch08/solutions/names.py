"""Keep two scoped filenames separate at the receiving desk.
Book: Chapter 8, section 8.4
Run: python ch08/solutions/names.py
"""
import asyncio
from google.adk.artifacts import InMemoryArtifactService
from google.genai import types


async def main():
    store = InMemoryArtifactService()
    scope = dict(app_name="desk", user_id="blue", session_id="P7")
    index = {}
    for name, text in [("slip.txt", "12 units"), ("count.txt", "8 units")]:
        version = await store.save_artifact(
            **scope, filename=name, artifact=types.Part(text=text))
        index[name] = version
    for name, version in index.items():
        part = await store.load_artifact(**scope, filename=name, version=version)
        print(name, version, part.text)


if __name__ == "__main__":
    asyncio.run(main())
