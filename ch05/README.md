# Give an agent a Python tool

From the folder containing lab.py, run these commands with the interpreter from Section 1.2.

```bash
.venv/bin/python lab.py start 05 --work try05
.venv/bin/python lab.py demo try05
.venv/bin/python lab.py run try05 --action baseline
.venv/bin/python lab.py check try05
```

Replace baseline with missing, wrong-type, offline or positive. Compare the requested argument, returned fields and counts. Edit the outage handler in work/try05/task.py for the failure experiment in Section 5.4. start.py contains Listings 5.1, 5.2, 5.3 and 5.4.
