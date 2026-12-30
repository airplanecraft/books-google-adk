# Test four review decisions

From the folder containing lab.py, use the Python environment from Chapter 1.
On Windows replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`.

```bash
.venv/bin/python lab.py start 14 --work try14
.venv/bin/python lab.py demo try14
.venv/bin/python lab.py run try14 --code P7
.venv/bin/python lab.py check try14
.venv/bin/python ch14/solutions/regression.py work/try14/task.py
.venv/bin/python ch14/solutions/migration.py
.venv/bin/python -m unittest discover -s tests -p test_ch14.py
```

Edit work/try14/task.py. Pass the path to the edited file as shown above. With no argument the script checks the packaged original.
The migration exercise loads the supplied original. Both run offline.

start.py contains Listings 14.1, 14.2 and 14.3.
solutions/regression.py contains Listing 14.4.
