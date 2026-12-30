# Prevent Duplicate and Outdated Writes

From the companion directory run `python lab.py start 16 --work try16`, then `python lab.py run try16` and `python lab.py check try16`. Each run publishes its new database at `work/try16/filing.sqlite`.

| File | Listing | Use |
|---|---|---|
| start.py | 16.1 | Run the two callers and drop the reply after commit. |
| register.py | 16.2 | Compare and insert in one transaction. |
| verify.py | | Check the saved replies, authority and filing rows. |

The baseline ends with `filed R1 rows=1`. Exercises are in solutions/identity.py and solutions/approval.py.
