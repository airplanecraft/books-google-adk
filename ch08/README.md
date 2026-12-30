# Route Work with a Graph

At the folder containing lab.py, use the Python 3.12 environment from Chapter 1. On Windows use `.\.venv\Scripts\python.exe` in place of `.venv/bin/python`.

```sh
.venv/bin/python lab.py start 08 --work try08
.venv/bin/python lab.py demo try08
.venv/bin/python lab.py run try08 --code P7
.venv/bin/python lab.py check try08
```

Edit `work/try08/task.py`. The helper `ch08/packet.py` supplies synthetic inputs. Use P8 for a same-revision disagreement, P9 for an old form, P10 for an absent form plus a failed invoice read, and an unlisted code for two completed empty reads. Each run starts fresh. Check compares the last saved report with the original fixture contract.

start.py contains Listings 8.1, 8.2, 8.3 and 8.4. The last event for P7 reads `end request_signature`.

After the exercises, run the corresponding reference from the same folder.

```sh
.venv/bin/python ch08/solutions/source_swap.py
.venv/bin/python ch08/solutions/history.py
.venv/bin/python ch08/solutions/fault_copy.py
```

The last file preserves the failed P7 working copy used in the recording.
