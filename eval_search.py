"""Test the help article search: does each question find the right article, or none?"""
import numpy as np
from google import genai

client = genai.Client()
EMBED_MODEL = "gemini-embedding-001"
MIN_SCORE = 0.65

# Same articles as assistant.py. If you change them there, change them here too.
ARTICLES = {
    "export": "Report export fails: Check that the user's profile or permission set has the Export Reports permission. For large reports, filter to a shorter date range and export again.",
    "login": "Login problems: Ask the user to reset their password. If many users are locked out, check the login hours and IP restrictions.",
    "checkout": "Checkout errors: Check the payment gateway status page, then review the error logs from the time the problem started.",
    "dashboard": "Dashboard appearance: Users can change dashboard themes and layout from the dashboard edit screen.",
}

# (case summary, expected article or None). The assistant searches with the summary, not the whole email.
TESTS = [
    ("Users are unable to export weekly reports.", "export"),
    ("Several team members cannot sign in since this morning.", "login"),
    ("Customers see an error when paying at checkout.", "checkout"),
    ("User wants to change the colours on their dashboard.", "dashboard"),
    ("Customer was charged twice on their monthly invoice and wants a refund.", None),
    ("Customer wants to cancel their subscription.", None),
    ("Customer asks how to update the credit card used for billing.", None),
    ("The mobile app crashes when uploading a photo.", None),
    ("Customer needs help.", None),
]


def embed(texts):
    result = client.models.embed_content(model=EMBED_MODEL, contents=texts)
    vectors = np.array([e.values for e in result.embeddings])
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


names = list(ARTICLES)
article_vectors = embed(list(ARTICLES.values()))
question_vectors = embed([question for question, _ in TESTS])

passed = 0
right_scores = []
none_scores = []

for (question, expected), vector in zip(TESTS, question_vectors):
    scores = article_vectors @ vector
    best = int(np.argmax(scores))
    score = float(scores[best])
    got = names[best] if score >= MIN_SCORE else None

    if expected is None:
        none_scores.append(score)
    elif names[best] == expected:
        right_scores.append(score)

    ok = got == expected
    passed += ok
    print(f"{'PASS' if ok else 'FAIL'}  {score:.3f}  expected={expected}  got={got}  | {question}")

print(f"\nPassed {passed} of {len(TESTS)}")
if right_scores:
    print(f"Lowest score for a correct article: {min(right_scores):.3f}")
print(f"Highest score for a 'none' question: {max(none_scores):.3f}")