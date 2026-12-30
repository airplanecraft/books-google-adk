# Claims intake

From the package root, use the Python environment in the main README.

    .venv/bin/python lab.py start 15 --work try15
    .venv/bin/python lab.py demo try15
    .venv/bin/python lab.py run try15 --code P7
    .venv/bin/python lab.py check try15

On Windows replace the interpreter with `.\.venv\Scripts\python.exe`.
`start` copies input.json and task.py. Edit those copies. A first run
per case executes the experiment. Later default runs audit the existing case.
For another experiment choose a new number or workspace.

intake.py contains Listing 15.1 (join).

start.py contains Listing 15.2 (schedule).

review.py contains Listing 15.3 (pause).

ledger.py contains Listing 15.4 (commit).

Use `run try15 --code P82 --action ACTION` after `lab.py`.
Each invocation may use a new interpreter. Keep the workspace name.
`intake`, `correct`, and `reopen` import input.json revisions 1, 2, and 3.
`open` asks for the current revision, `accept` and `hold` answer it locally.
`late` presents a reply for the previous revision and checks for its saved request.
`send` submits the current revision to the claims desk, `old` submits the previous one.
`audit` reads the current packet and every handoff for the case.
`mine` runs your tuple of action names in task.py. An empty tuple runs no steps.
A final audit of the unchanged fixture with exactly the revision 3 receipt passes check.
A hold or fault intentionally leaves the success criterion unmet.

Use these two independent queries after the P28 experiment. Substitute your
workspace name and case number for another run. Check the path first so that
SQLite opens the existing desk.db. The first query lists the actual receipts.
The second returns a count even when the first has no rows.

    .venv/bin/python -m sqlite3 work/try15/desk.db "SELECT revision, desk, receipt FROM handoffs WHERE code='P28';"
    .venv/bin/python -m sqlite3 work/try15/desk.db "SELECT count(*) FROM handoffs WHERE code='P28';"

The program stores synthetic raw evidence only in the local business database.
The report exposes source names, versions and the receipt. The review service
saves the local review session in sessions.db. The reader plays the reviewer.
Offline runs make no model or network calls.

Run exercises from the package root with:
`python ch15/solutions/hold.py` and `python ch15/solutions/newcase.py`.
Run chapter tests with `python -m unittest discover -s tests -p test_ch15.py`.
