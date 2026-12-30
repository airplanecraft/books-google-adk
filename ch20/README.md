# Verify purchase-order receipts

Use the interpreter from Section 1.2. Run from the companion directory.

```sh
python lab.py start 20 --work try20
python lab.py check try20 --entry
python lab.py demo try20
python lab.py run try20 --action baseline
python lab.py check try20
```

Complete both rules in work/try20/task.py. Each action loads a full receiving snapshot from orders.json. The ADK node uses a local session and writes accepted results to dock.sqlite. receiving.py contains Listing 20.1 and covers the conditional receipt. Follow Section 20.4 for a fresh order and run the independent checks on your completed task.

```sh
python ch20/assess.py work/try20/task.py
```
