# Route Work with a Graph

From the kit root, run `python lab.py start 11 --work try11` followed by `python lab.py run try11`. The baseline ends with `end ready`. Verify with `python lab.py check try11`.

| File | Listing | Purpose |
|---|---|---|
| start.py | 11.1, 11.2 | Connect desk functions and emit the chosen route |
| policy.py | 11.3, 11.4 | Check each reply and choose a disposition |
| slips.json | | Two independently versioned local responses |
| verify.py | | Verify current observations and terminal output |
| solutions/third.py | | Add source C to a working fixture |
| solutions/coverage.py | | Test all rules for each third-source class |

Run a different case with `python lab.py run try11 --action mixed`. Exercise commands are `python ch11/solutions/third.py work/try11 12` and `python ch11/solutions/coverage.py fixed`.
