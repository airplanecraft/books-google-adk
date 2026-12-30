Run commands in the directory containing lab.py using the Chapter 1 environment.

start.py contains Listings 13.1, 13.2, 13.3 and 13.4.

```bash
.venv/bin/python lab.py start 13 --work try13
.venv/bin/python lab.py demo try13
.venv/bin/python lab.py run try13 --code P7
.venv/bin/python lab.py check try13
.venv/bin/python ch13/solutions/independent.py
.venv/bin/python ch13/solutions/rollback.py
.venv/bin/python ch13/solutions/wrong.py
```

Windows uses .venv\Scripts\python.exe. Each run creates and closes a temporary
SQLite case database. work/try13/result.txt retains the last run's output.
