# Audit recorded Gemini calls offline

From the companion root run `python lab.py start 10 --work try10`, then
`python lab.py check try10 --entry` and `python lab.py demo try10`.
Use the interpreter set up in Section 1.2. The starter includes a byte-for-byte
copy of the first-edition live/observations.txt under observations.json.
Each line is a JSON object. The compare action uses the bundled Chapter 5
scripted stock model in stock_fixture.py through ADK. The cut action edits an in-memory copy.

- start.py · Listing 10.1, reads one observation per line.
- start.py · Listing 10.2, distinguishes a missing response from a null field.
- Run either exercise solution directly from the companion root.
