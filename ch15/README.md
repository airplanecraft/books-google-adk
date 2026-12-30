# Recover from partial failure

From the companion root run `python lab.py start 15 --work try15`, then `python lab.py run try15` and `python lab.py check try15`. Subsequent runs keep the completed reads in that workspace.

| File | Purpose |
|---|---|
| start.py | Listings 15.1, 15.2, 15.3, deadline, retry loop and reuse decision |
| settings.json | Request identity and attempt limit |
| verify.py | Compare the log and saved source records |
| solutions/limit.py | Run the transient read under two attempt budgets |
| solutions/identity.py | Compare two requests with the same packet and revision |
