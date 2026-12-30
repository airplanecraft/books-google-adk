# Recover from Partial Failure

From the code package root, run the following commands.

```bash
.venv/bin/python lab.py start 12 --work try12
.venv/bin/python lab.py demo try12
.venv/bin/python lab.py run try12 --code P7
.venv/bin/python lab.py check try12
```

On Windows use `.\.venv\Scripts\python.exe`. Edit `work/try12/task.py`.
P8 changes revision, P9 returns a missing invoice, and P10 exhausts its read budget.

start.py contains Listings 12.1, 12.2 and 12.3.

The changed working copies in `solutions/completed.py` and `solutions/mixed.py`
are the two deliberately incorrect experiments. Copy one over your own
`work/try12/task.py` to repeat its run. Copy `ch12/start.py` there to restore it.
