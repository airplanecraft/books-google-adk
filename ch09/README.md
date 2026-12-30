# Chapter 9 · Parallel checks

From the folder containing lab.py, use the Python installed in Chapter 1.

    .venv/bin/python lab.py start 09 --work try09
    .venv/bin/python lab.py demo try09
    .venv/bin/python lab.py run try09 --code P7
    .venv/bin/python lab.py check try09

start.py contains Listings 9.1 and 9.2.

Use P8 for duplicate forms, P9 for an old invoice, P10 for a failed invoice read and P11 for a corrected pair. Other valid codes use the first-revision conflict. Each command runs locally. On Windows substitute .\.venv\Scripts\python.exe for .venv/bin/python.

    .venv/bin/python ch09/solutions/copies.py
    .venv/bin/python ch09/solutions/dispatch.py
    .venv/bin/python ch09/solutions/lost.py
