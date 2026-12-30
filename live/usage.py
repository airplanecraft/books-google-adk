"""Read local request counts and conservative cost estimates without a key.
Book: Chapter 4, section 4.4
Run: python -m live.usage
"""
import sqlite3
from pathlib import Path


def report(path: Path):
    if not path.is_file():
        print("No local usage yet.")
        return
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
        print("chapter status requests input output estimated_CAD")
        rows = db.execute("""SELECT feature, status, count(*), sum(input), sum(output),
                          sum(microcad) FROM calls GROUP BY feature, status ORDER BY feature""")
        for chapter, status, count, prompt, output, cost in rows:
            print(chapter, status, count, prompt, output, f"{cost / 1_000_000:.6f}")


if __name__ == "__main__":
    report(Path("work/live/usage.db").resolve())
