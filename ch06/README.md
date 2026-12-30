# Validate structured evidence with Pydantic

From the directory containing lab.py, use the environment from Chapter 1.
On Windows replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`.

```bash
.venv/bin/python lab.py start 06 --work try06
.venv/bin/python lab.py demo try06
.venv/bin/python lab.py run try06 --code P7
.venv/bin/python lab.py check try06
```

Edit work/try06/task.py. P8 omits the first invoice value, P9 supplies a number
and P10 supplies an empty string. Revision 2 contains the corrected invoice.
The checker expects the original fixtures for each code. Use a fresh workspace
to compare your changes with the original program.

start.py contains Listings 6.1, 6.2, 6.3 and 6.4.

After attempting the exercises, run the reference answers from the same directory.

```bash
.venv/bin/python ch06/solutions/pair.py
.venv/bin/python ch06/solutions/address.py
```
