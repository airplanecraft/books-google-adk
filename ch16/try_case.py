"""Run a reader-authored example against a workspace copy.
Book: Chapter 16, section 16.4
Run: python ch16/try_case.py work/try16/task.py work/try16/example.py
"""
import runpy
import sys

if __name__ == "__main__":
    task = runpy.run_path(sys.argv[1])
    example = runpy.run_path(sys.argv[2])
    example["test"](task["reconcile"])
    print("Example passed.")
