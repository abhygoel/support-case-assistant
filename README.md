# Support Case Assistant

A small Python project that takes a customer email and turns it into a support case, with a suggested reply that a person approves before it goes anywhere. It runs on the Google Gemini API, saves cases to a Salesforce developer org, and uses made-up data.

## What it does

1. **Reads the email** and fills in priority, product and summary as structured output.
2. **Finds the matching help article** using embeddings and a similarity score (RAG). If nothing matches well enough, no reply is drafted.
3. **Drafts a reply** from that article only, then asks for approval (human in the loop). Sending is simulated.
4. **Creates a Case in Salesforce** with the priority, the summary as the subject, and the customer email and draft reply in the description, marked as approved or not sent.

## How to run it

You need Python 3, your own Gemini API key and a Salesforce developer org.

### Set up the Salesforce login

1. In Setup, open **External Client App Manager** and create a new app.
2. Enable OAuth, add the scope **Manage user data via APIs (api)**, and enter any valid callback URL (this flow does not use it).
3. Turn on **Client Credentials Flow**, then in the app's policies enable it again and choose a **Run As** user.
4. Copy the consumer key, consumer secret and your My Domain address.

In a real deployment, the Run As user should be a dedicated integration user with only the permissions it needs.

### Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-key-here"
export SF_CLIENT_ID="your-consumer-key"
export SF_CLIENT_SECRET="your-consumer-secret"
export SF_MY_DOMAIN="your-domain.develop.my.salesforce.com"
python3 sf_token_test.py
python3 assistant.py
```

The model is set by the `MODEL` line at the top of `assistant.py`. It processes the emails one by one and asks for approval whenever it drafts a reply. To try other emails, edit the `EMAILS` list near the bottom.

The connection to Salesforce is in `sf_case.py`. It requests an access token with the OAuth client credentials flow, reading the key and secret from environment variables, so no secret is stored in the code. The assistant connects once, reuses that connection for every case, and reconnects if the session expires.

## Triage and routing

`triage.py` adds a triage step that sorts each email as technical, billing or unclear. Technical emails go to the specialist that searches the help articles and drafts a reply for approval. Billing and unclear emails, emails with no matching article, and failures while handling an email are saved as Cases marked "Needs a person". The web screen uses the same triage step.

```bash
python3 triage.py
```

## Draft check

Every draft is checked by a second model call (`reflect.py`) for steps not in the help article, promised fix dates and refunds. A failing draft is rewritten once; if it fails again, the email goes to a person. `python3 reflect.py` tests the checker on one good and three bad replies (4 of 4 on the last run).

## Web screen

`app.py` is a Streamlit page: paste a customer email, check the case and the draft, edit the reply, then approve or reject. It is locked with a password.

To run it locally, set the keys above, then:

```bash
export APP_PASSWORD="choose-a-long-password"
streamlit run app.py
```

### Hosting

It is deployed on Streamlit Community Cloud from this repository. The five values (`GEMINI_API_KEY`, `SF_CLIENT_ID`, `SF_CLIENT_SECRET`, `SF_MY_DOMAIN` and `APP_PASSWORD`) are entered in the app's Secrets settings, never in the code.

## Tracing

`tracing.py` writes each run to `trace.jsonl`: how long each model call and Salesforce step took, token counts where available, the search score and whether the reply was approved. Email and reply text are not logged.

An earlier version logged in through the Salesforce CLI. Timing showed that connecting took about 3 seconds and creating a case under half a second, which is why the connection is reused.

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

## Experiments on a Mac

These run locally with made-up data and are not part of the hosted app.

### Local model

`eval_local.py` runs the five email tests on Gemma 4 through Ollama. It passed 5 of 5, at about 3.5 seconds per email, and no email left the machine.

```bash
ollama pull gemma4
pip install ollama
python3 eval_local.py
```

### Fine-tuning demo

A small Qwen model (2.5, 0.5B, 4-bit) is trained with LoRA to answer with invented desk codes. On eight test emails it got 0 right before training and 8 right after. This is a small demo, not proof it would work on real tickets.

```bash
pip install "mlx-lm[train]"
python3 finetune_data.py
python3 -m mlx_lm lora --model mlx-community/Qwen2.5-0.5B-Instruct-4bit --train --data desk_data --iters 200 --batch-size 4 --num-layers 8 --mask-prompt --adapter-path adapters
python3 finetune_test.py
```

## Limits

- The password screen does not limit guesses and is not real user management.
- The trace log is a local file, so it should not be relied on to persist on the hosted app.

- The help articles and emails are made up, and the test set is very small.