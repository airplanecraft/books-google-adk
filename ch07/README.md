# Choose between AgentTool and agent transfer

Run these commands from the directory containing lab.py. On Windows use
`.\.venv\Scripts\python.exe` in place of `.venv/bin/python`.

```bash
.venv/bin/python lab.py start 07 --work try07
.venv/bin/python lab.py demo try07
.venv/bin/python lab.py run try07 --code P7
.venv/bin/python lab.py check try07
```

In work/try07/task.py repeat consult in the loop to reproduce a mismatch.
Restore transfer and run and check again. Each route uses a new session.
The model replies are fixed. Only the routing mechanism is under test.

start.py contains Listings 7.1, 7.2 and 7.3.

Run each reference example from the same directory.

```bash
.venv/bin/python ch07/solutions/repeated.py
.venv/bin/python ch07/solutions/service.py
```
