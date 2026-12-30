# Deliver a claims handoff

Use the interpreter from Section 1.2 in the companion root.

```sh
python lab.py start 19 --work try19
python lab.py check try19 --entry
python lab.py demo try19
```

Complete the two functions in work/try19/task.py using Section 19.1. In execute, replace the last argument None with read_original. From the same directory run the following commands.

```sh
python lab.py run try19
python lab.py check try19
```

Use correct to create a matching attachment. Each invocation reopens the local ADK SQLite session. Follow Sections 19.2 and 19.3 to withdraw an original, restore it, replace the revision and retry delivery. The resource reader in resources.py appears in Listing 19.1. The fixed local reviewer uses no model account.
