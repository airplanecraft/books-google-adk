# Adapt the workflow to purchase orders

From the package root, use Python 3.12 with requirements.lock installed.
On Windows use `.\.venv\Scripts\python.exe` for `.venv/bin/python`.

```sh
.venv/bin/python lab.py start 16 --work try16
.venv/bin/python lab.py demo try16
.venv/bin/python lab.py run try16 --code P7
.venv/bin/python lab.py check try16
```

Edit the two decision functions in work/try16/task.py. The untouched copy
produces unfinished decisions and fails acceptance. Run and check again.
Each run keeps its three report lines in work/try16/result.txt. The local
ADK session and business databases are independent and temporary.
check.py loads your copy, varies the target and event order, and queries
the new database. It stops at the first mismatch.

start.py contains Listing 16.1 (decisions).

Supply work/try16/example.py with a function test(reconcile). Raise an
AssertionError if your predicted tuple differs. Run your independent test:

```sh
.venv/bin/python ch16/try_case.py work/try16/task.py work/try16/example.py
```

After submission, run both reference answers and their regression check:

```sh
.venv/bin/python ch16/solutions/order.py
.venv/bin/python ch16/solutions/counterexample.py
.venv/bin/python -m unittest discover -s tests -p test_ch16.py
```
