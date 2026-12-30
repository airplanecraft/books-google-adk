# Live Gemini Lab

Two agents can give the same answer. Which one was responsible for it? Try the two Chapter 7 routes and compare the event authors. The other probes let you trace a packet number from a user message to an inventory lookup or a structured record.

This optional supplement uses standard text requests to Gemini 3.1 Flash-Lite through Google ADK. It sends fictional cases and tool results to Google and may incur charges. All 16 core labs still run offline after installation. Never use customer records or real claims here.

## Inspect a run without a key

Start in the directory containing lab.py after Section 1.2. On Windows replace `.venv/bin/python` with `.\.venv\Scripts\python.exe`. Open [the recorded events](observations.txt), one JSON object per case. Cover the author field in both Chapter 7 rows. Predict it from the tool name. Check the saved results locally.

```bash
.venv/bin/python -m live.run
.venv/bin/python -m unittest discover -s tests -p test_live.py
```

The first command previews the opt-in switch. The tests include negative examples and replay the saved decisions without contacting Google.

## Run a real request

1. Review [Google's Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) and your project settings. Obtain your own key from [AI Studio](https://aistudio.google.com/api-keys).
2. Create a private plain text file named `.env` beside `lab.py`. Write a single line with `GEMINI_API_KEY=` followed by your key. Keep this file out of version control and shared archives. You can also pass `--env-file` with a path to a private file outside the project.
3. Start with the two acknowledgement requests. Then inspect the local usage ledger.

```bash
.venv/bin/python -m live.run --live --chapter 04
.venv/bin/python -m live.usage
```

Run the other chapters separately by changing 04 to 05, 06 or 07. Alternatively run all nine cases once with `.venv/bin/python -m live.run --live`. Each tool interaction may involve multiple model calls. Exit 0 means all selected checks passed, 1 means at least one observation failed, and 2 means the run stopped early. Review the last completed row and usage before retrying.

## Read the evidence

| Chapter | Change | Required observation |
|---|---|---|
| 4 | P07, then P8 | The reply keeps every digit, including the leading zero. |
| 5 | P7, P8, P9 | One lookup gets the requested code. Only P7 has quantity zero. P8 is missing and P9 is unavailable. |
| 6 | Change only the invoice label from A to B | The JSON changes its value while keeping case P7 and integer revision 2. Extra fields fail validation. |
| 7 | Consult the desk, then transfer to it | Both replies say conflict. The first comes from intake after a desk result. The second comes from desk after transfer_to_agent. |

Try a counterexample without another paid call. Copy the P8 observation into a test, change only the requested code in the tool arguments to P7 and keep the final answer. The check must reject it. A plausible reply alone cannot establish which record was read.

The comparisons deliberately require exact labels and call sequences. A wording change can fail this exercise even when the meaning is reasonable. These small examples cannot establish a model's reliability across requests.

## Spending and scope

The gateway uses one attempt per request, limits output to 512 tokens and records each reservation in `work/live/usage.db`. It allows up to 24 requests per ledger and stops before the next reservation would exceed CAD 1. An interrupted request keeps a CAD 0.02 reservation. The ledger persists across runs in this folder. A new copy has its own ledger. The limit is local to this exercise and cannot cap your Google account.

The estimate uses USD 0.25 per million input tokens and USD 1.50 per million output tokens, a conservative conversion assumption of CAD 2 per USD, and rounding up per request. Prices and exchange rates can change. Check your provider for actual charges. The usage ledger stores counts and estimates without the key, prompts or replies.
