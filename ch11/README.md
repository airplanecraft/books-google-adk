# Resume a Review with SQLite

From the folder containing lab.py, use the environment from Section 1.2. On Windows use `.\.venv\Scripts\python.exe` for `.venv/bin/python`. Commands run sequentially. A workspace stays at its original path between commands.

```bash
.venv/bin/python lab.py doctor
.venv/bin/python lab.py start 11 --work try11
.venv/bin/python lab.py demo try11
.venv/bin/python lab.py run try11 --action start
.venv/bin/python lab.py run try11 --code P7
.venv/bin/python lab.py run try11 --action answer
.venv/bin/python lab.py check try11
```

## Listings

memory_probe.py contains Listing 11.1.

engine.py contains Listings 11.2 and 11.3.

## Input and actions

The starting current.json has case P7, positive integer revision 2, and matching form and invoice identifiers. To try a different packet, change case in a fresh workspace and supply the matching --code on each run. Use --action start to open a ticket, --action answer to deliver answer.json, or omit --action to inspect the index. To start over, choose a fresh workspace name. Keep the old folder to inspect its evidence.

Opening a ticket creates a fresh ticket.json reply template. When answer.json already exists, the desk preserves it for the replay experiment. Copy the new template into answer.json only when you intend to reply to the new request. Keep its generated call field. Use reviewer as the actor and accept or hold as the decision. The local role strings are exercise fixtures.

## Exercises

Each reference script copies the lab to a temporary directory, launches separate interpreters, checks the stored rows and cleans up its own copy.

```bash
.venv/bin/python ch11/solutions/hold.py
.venv/bin/python ch11/solutions/cycle.py
.venv/bin/python -m unittest discover -s tests -p test_ch11.py
```
