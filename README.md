# Google ADK, Step by Step

[Companion repository](https://github.com/airplanecraft/books-google-adk) for the first edition, December 2026. The 16 Python labs use Google ADK 2.17.1, synthetic cases and scripted responses. The core labs require no live model, account or API key.

[Download the first edition](https://github.com/airplanecraft/books-google-adk/archive/refs/tags/v2026.12.1.zip) or clone this repository. Extract the ZIP and open the folder containing `lab.py`. You can rename it `packet-lab` to match the book. For the sample chapters, start with Chapter 1, then try 5, 9 and 11.

The code uses the [MIT license](LICENSE). See [corrections](ERRATA.md) or [report an issue](https://github.com/airplanecraft/books-google-adk/issues).

## Optional Live Gemini Lab

[Try the Chapter 4–7 probes](live/README.md) after installation. You can inspect recorded outputs offline. Only the explicit `--live` mode sends synthetic inputs to Google and requires your own API key. Charges may apply.

## Quick start

From the folder with lab.py, use Python 3.12. On macOS or Linux run the following. On Windows use py -3.12 for python3.12 and .\.venv\Scripts\python.exe for .venv/bin/python. Installation needs network access. The remaining commands work offline.

    python3.12 -m venv .venv
    .venv/bin/python -m pip install -r requirements.lock
    .venv/bin/python lab.py doctor
    .venv/bin/python lab.py start 01 --work try01
    .venv/bin/python lab.py run try01 --code P7
    .venv/bin/python lab.py check try01
    .venv/bin/python lab.py start 02 --work try02
    .venv/bin/python lab.py demo try02
    .venv/bin/python lab.py run try02
    .venv/bin/python lab.py check try02

Choose new names for a fresh attempt. Edit your own work/NAME/task.py and the workspace input files named in the chapter. Keep the packaged originals intact. The run command executes that Python file. The checker reads the latest saved result, so rerun after every edit. Do not run files from an untrusted source.

For Chapters 3 through 5, replace 03 and try03 below with the chapter number and workspace name. In Chapter 4, make the edit in Section 4.4 before expecting the check to pass.

    .venv/bin/python lab.py start 03 --work try03
    .venv/bin/python lab.py demo try03
    .venv/bin/python lab.py run try03 --code P7
    .venv/bin/python lab.py check try03

## Independent labs

Choose any later chapter from the same package root. The starter for each chapter includes the inputs you need. Its README gives the corresponding commands. Use your own workspace name consistently. For example, to reverse the order of the reads in Chapter 9, run the following.

    .venv/bin/python lab.py start 09 --work try09
    .venv/bin/python lab.py demo try09
    .venv/bin/python lab.py run try09 --code P7
    .venv/bin/python lab.py check try09

The header identifies your workspace and the local lab format (v1). Look inside the rows for the revision of the business record. Demo uses the original program in isolation. Run uses your copy and clears the previous result before it starts. Check grades saved observations. A check can pass for a correct refusal or an unanswered request. Inspect the decision itself.

For Chapter 11, keep the workspace in place between commands. A second terminal must start in this same folder. Each command launches a separate Python process.

    .venv/bin/python lab.py start 11 --work try11
    .venv/bin/python lab.py run try11 --action start
    .venv/bin/python lab.py run try11 --action answer
    .venv/bin/python lab.py check try11

All database writes are local. Run one command at a time in a given workspace. Reviewers and packets are fixtures. Keep real records, access tokens and customer information out of these exercises.

After the exercises, compare your answers with the following programs. They are listed in exercise order. The final command runs the tests. Some tests intentionally trigger ADK diagnostics. Check the final unittest status.

    .venv/bin/python ch01/solutions/exact.py
    .venv/bin/python ch01/solutions/library.py
    .venv/bin/python ch02/solutions/repair.py
    .venv/bin/python ch02/solutions/stock.py
    .venv/bin/python ch03/solutions/repair.py
    .venv/bin/python ch03/solutions/booking.py
    .venv/bin/python ch04/solutions/change.py
    .venv/bin/python ch04/solutions/diagnose.py
    .venv/bin/python ch05/solutions/retry.py
    .venv/bin/python ch05/solutions/balance.py
    .venv/bin/python ch06/solutions/pair.py
    .venv/bin/python ch06/solutions/address.py
    .venv/bin/python ch07/solutions/repeated.py
    .venv/bin/python ch07/solutions/service.py
    .venv/bin/python ch08/solutions/history.py
    .venv/bin/python ch08/solutions/source_swap.py
    .venv/bin/python ch09/solutions/copies.py
    .venv/bin/python ch09/solutions/dispatch.py
    .venv/bin/python ch10/solutions/pairs.py
    .venv/bin/python ch10/solutions/refusal.py
    .venv/bin/python ch11/solutions/hold.py
    .venv/bin/python ch11/solutions/cycle.py
    .venv/bin/python ch12/solutions/repair.py
    .venv/bin/python ch12/solutions/manifest.py
    .venv/bin/python ch13/solutions/independent.py
    .venv/bin/python ch13/solutions/rollback.py
    .venv/bin/python ch14/solutions/regression.py
    .venv/bin/python ch14/solutions/migration.py
    .venv/bin/python ch15/solutions/hold.py
    .venv/bin/python ch15/solutions/newcase.py
    .venv/bin/python ch16/solutions/order.py
    .venv/bin/python ch16/solutions/counterexample.py
    .venv/bin/python -m unittest discover -s tests
