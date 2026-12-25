# Support Case Assistant

A small Python project that takes a customer email and turns it into a support case, with a suggested reply that a person approves before it goes anywhere. It runs on the Google Gemini API, saves cases to a Salesforce developer org, and uses made-up data.

## What it does

1. **Reads the email** and fills in priority, product and summary as structured output.
2. **Finds the matching help article** using embeddings and a similarity score (RAG). If nothing matches well enough, no reply is drafted.
3. **Drafts a reply** from that article only, then asks for approval (human in the loop). Sending is simulated.
4. **Creates a Case in Salesforce** with the priority, the summary as the subject, and the customer email and draft reply in the description, marked as approved or not sent.

## How to run it

You need Python 3, your own Gemini API key, the Salesforce CLI and a Salesforce developer org.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install google-genai numpy pydantic simple-salesforce
sf org login web --alias devorg
export GEMINI_API_KEY="your-key-here"
python3 assistant.py
```

The model is set by the `MODEL` line at the top of `assistant.py`. It processes the emails one by one and asks for approval whenever it drafts a reply. To try other emails, edit the `EMAILS` list near the bottom.

The connection to Salesforce is in `sf_case.py`. It gets the access token from the Salesforce CLI when it runs, so no password or token is stored in the code. The assistant connects once, reuses that connection for every case, and reconnects if the session expires.

## Tracing

`tracing.py` writes each run to `trace.jsonl`: how long each model call and Salesforce step took, token counts where available, the search score and whether the reply was approved. Email and reply text are not logged.

Timing showed that connecting to Salesforce took about 3 seconds and creating a case under half a second, so the connection is now reused.

## Testing

`eval_call.py` checks the classification step (priority and sentiment) against emails with expected answers, retries on temporary errors and reports token use.

`eval_search.py` checks that each case summary finds the right help article, or none when no article covers it.

What I learned:

- Writing down what High, Medium and Low mean fixed a failing test.
- One test tries prompt injection. It passed, but one test does not prove the system is safe.

## Other files

These are the learning exercises that led to the project.

- `first_call.py`: a first API call with a system instruction
- `structured_call.py`: structured output
- `rag_call.py`: a tiny RAG example
- `agent_call.py`: a hand-written tool loop with two tools

## Limits

- The help articles and emails are made up, and the test set is very small.