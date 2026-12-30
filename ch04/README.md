# Inspect a model request

From the folder containing lab.py, create a fresh copy and inspect its starting behavior.

```bash
.venv/bin/python lab.py start 04 --work try04
.venv/bin/python lab.py demo try04
.venv/bin/python lab.py run try04 --code P7
```

Edit INSTRUCTION in work/try04/task.py to read "Desk: repeat the packet number." Run again and check. Check grades the edited instruction. The fixed reply stays "received". A fresh local session is created for each call. Windows uses .\.venv\Scripts\python.exe.

```bash
.venv/bin/python lab.py run try04 --code P7
.venv/bin/python lab.py check try04
```

start.py contains Listings 4.1, 4.2 and 4.3.
