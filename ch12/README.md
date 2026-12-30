# Run Parallel Checks with Dynamic Workflows

From the companion root run `python lab.py start 12 --work try12`, then `python lab.py run try12 --action reverse` and `python lab.py check try12`. Look for B finishing first, followed by A and B slot rows and `route ready`.

| File | Listing | Purpose |
|---|---|---|
| start.py | 12.1, 12.2 | Schedule ADK children and gate local reads |
| merge.py | 12.3 | Check source identity and merge slot records |
| slips.json | | Original P7 requests and synthetic replies |
| verify.py | | Check the saved schedule, evidence and route |

Exercises use `solutions/third.py` and `solutions/absence.py`, each taking the name of a fresh chapter 12 workspace. Use `solutions/change.py` to make a single change as shown in the chapter.
