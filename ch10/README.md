# Pause a Workflow for Human Review

From the package root, run `.venv/bin/python lab.py start 10 --work try10`, then `.venv/bin/python lab.py demo try10`. Run the editable copy with `.venv/bin/python lab.py run try10 --code P7` and compare the saved rows with `.venv/bin/python lab.py check try10`. On Windows use `.\.venv\Scripts\python.exe`. Each demo or run opens a fresh in-memory desk. A pending request survives between the two turns inside that process.

review.py contains Listings 10.1, 10.2 and 10.3.

Edit the choices in `work/try10/task.py`. Use `None` for silence, `"hold"` for refusal and `"accept"` for agreement. Check grades the original assignment. Its mismatch after a deliberate refusal is expected.

From the package root, run `.venv/bin/python ch10/solutions/refusal.py` and `.venv/bin/python ch10/solutions/pairs.py` to compare your answers. The first file also supplies the editable copy used to record the refusal. The second changes the cases and revision.
