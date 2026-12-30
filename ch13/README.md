# Chapter 13 · Pause a Workflow for Human Review

From the companion root run:

```sh
python lab.py start 13 --work try13
python lab.py run try13
python lab.py check try13
```

Each run opens a fresh in-memory ADK session. Compare `--action silent`, `other-call`, `stale`, `refuse`, and `duplicate` with the baseline. For isolated reply-field checks use `wrong-case`, `wrong-source`, `wrong-id`, `wrong-name`, or `unknown`. The local packet contains synthetic evidence.

- reviewer.py · Listing 13.1 · interrupt and read the answer.
- reviewer.py · Listing 13.2 · match a reply before delivery.
- reviewer.py · Listing 13.3 · send the permitted choice.
