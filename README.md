# Support Case Assistant

A small Python project that takes a customer email and turns it into a support case, with a suggested reply that a person approves before it goes anywhere. It runs on the Google Gemini API with made-up data.

## What it does

1. **Reads the email** and fills in priority, product and summary as structured output.
2. **Finds the matching help article** using embeddings and a similarity score (RAG). If nothing matches well enough, no reply is drafted.
3. **Drafts a reply** from that article only, then asks for approval (human in the loop). Sending is simulated.
4. **Saves the case** to a local `cases.json` file, including whether the reply was approved.

## How to run it

You need Python 3 and your own Gemini API key.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install google-genai numpy pydantic
export GEMINI_API_KEY="your-key-here"
python3 assistant.py
```

The model is set by the `MODEL` line at the top of `assistant.py`. To try another email, edit the `email` line near the bottom.

## Testing

`eval_call.py` checks the classification step (priority and sentiment) against emails with expected answers, retries on temporary errors and reports token use.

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
