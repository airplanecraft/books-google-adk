# Give an agent a Python tool

From the package root, create a separate workspace with
`.venv/bin/python lab.py start 05 --work try05`. Run the untouched example
with `.venv/bin/python lab.py demo try05`, then run your copy with
`.venv/bin/python lab.py run try05 --code P7` and verify its saved events
with `.venv/bin/python lab.py check try05`. On Windows substitute
`.\.venv\Scripts\python.exe` for `.venv/bin/python`.

Edit only `work/try05/task.py`. P7 has zero units, P12 has four, P9
simulates an outage, and other valid codes have no row. Registering stock
directly reproduces an unhandled source exception. Restore lookup and rerun.
The script, runner, and source all run locally. No account or API key is used.

start.py contains Listings 5.1, 5.2, 5.3 and 5.4.
