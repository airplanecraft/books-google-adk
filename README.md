# Google ADK, Step by Step · Second edition

Extract packet-lab.zip into a new folder. Open a terminal in the folder containing lab.py. Use all 20 chapter folders from this edition together. Keep any first-edition workspaces separate.

Install Python 3.12. On macOS or Linux run the commands below. On Windows replace python3.12 with py -3.12 and .venv/bin/python with .\.venv\Scripts\python.exe. Installation requires an internet connection. The exercises use local functions and scripted model replies without keys or remote inference.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python lab.py doctor
.venv/bin/python lab.py start 01 --work try01
.venv/bin/python lab.py run try01 --code P7
.venv/bin/python lab.py run try01 --code P8
.venv/bin/python lab.py check try01
.venv/bin/python lab.py start 02 --work try02
.venv/bin/python lab.py demo try02
.venv/bin/python lab.py run try02
.venv/bin/python lab.py check try02
```

Check for Edition 2 in doctor. Keep the same terminal directory throughout. Edit only the files in your working copy as directed. Use a fresh name for a new attempt at the whole chapter. Each run keeps a numbered record in history. An incomplete attempt leaves no current result to verify. A demo uses the supplied file and leaves the current result unchanged.

For the later chapters, follow the printed commands in the selected chapter. Every chapter uses a separate workspace. A verified refusal means that the program handled the test case as expected. For Chapters 3–20 the current result is a JSON document with an action and a list of output lines.

## After the exercises

Run each solution from the same folder using your environment's Python.

```sh
.venv/bin/python ch01/solutions/exact.py
.venv/bin/python ch01/solutions/library.py
.venv/bin/python ch02/solutions/repair.py
.venv/bin/python ch02/solutions/stock.py
```

[Companion repository](https://github.com/airplanecraft/books-google-adk) · [MIT license](LICENSE)

## Chapters 3 through 18

Stay in the packet-lab folder. Use your chapter number in place of 03. For example, run these one at a time for Chapter 3. If the name already exists, pick a fresh name and use it for all four commands.

```sh
.venv/bin/python lab.py start 03 --work try03
.venv/bin/python lab.py demo try03
.venv/bin/python lab.py run try03
.venv/bin/python lab.py check try03
```

The default run uses the baseline action. Add --action followed by the experiment name to the run command when the chapter asks you to. Check the action and the returned rows in work/try03/result.txt. A local model may omit token counts. The message about missing token usage can appear even when your check succeeds.

| Chapter | Baseline observation | Exercise checks |
|---|---|---|
| 03 | Recall P7 in the same conversation | tests/test_03.py |
| 04 | Read the request before the fixed reply | tests/test_04.py |
| 05 | P7 has a stock count of zero | tests/test_ch05.py |
| 06 | P7 can be read when selected | tests/test_solutions06.py |
| 07 | The quantities disagree | tests/test_07.py |
| 08 | The older slip says 12 units | tests/test_08_solutions.py |

Use the interpreter from Section 1.2 to run the check scripts. For instance, run .venv/bin/python tests/test_03.py. Each chapter keeps reference answers in chNN/solutions.

For Chapters 6, 8, 10, 14, 15, 18, 19 and 20, you can test your starting point. For example, run .venv/bin/python lab.py check try06 --entry or .venv/bin/python lab.py check try08 --entry after starting the matching workspace. Use the name you chose. The questions read your prediction in the terminal and leave the workspace files alone.

## From the handoff to the register

Chapters 9 and 10 compare a local handoff with nine historical observations. Chapter 10 reads those files locally. It never calls Gemini.

Chapters 11 and 12 test routing with missing or late evidence. Chapter 13 checks a reply against its session and source. Start a new Chapter 14 workspace to try the saved review. Preserve the SQLite file and the indexed originals together.

Follow request R1 through Chapters 15 to 18. Each lab supplies a fresh case. Compare business rows and request identifiers. For each chapter from 9 through 20 use the corresponding test file, for example:

```sh
.venv/bin/python tests/test_16.py
```

## Complete the last two projects

For Chapters 19 and 20, run the demo first, then implement the two functions in your own task.py. The unmodified starter cannot pass the check. Use each chapter's assessment command after the individual cases. Do not use customer data or a real claims database.
