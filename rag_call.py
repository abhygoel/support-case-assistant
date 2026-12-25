import numpy as np
from google import genai
from google.genai import types

client = genai.Client()

EMBED_MODEL = "gemini-embedding-001"
CHAT_MODEL = "gemini-3.5-flash"

# 1. Our small knowledge base. Each snippet is one chunk.
chunks = [
    "Flows: Record-triggered Flows run automatically when a record is created or updated. Use them to update fields or send emails without code.",
    "Validation rules: A validation rule blocks a record from being saved if its formula returns true. Use it to enforce data quality.",
    "Permission sets: Permission sets grant extra access to specific users without changing their profile.",
    "Sandboxes: A sandbox is a copy of your production org used for testing. Developer sandboxes hold configuration only, not data.",
]

# 2. Turn every chunk into numbers, once.
chunk_result = client.models.embed_content(model=EMBED_MODEL, contents=chunks)
chunk_vectors = np.array([e.values for e in chunk_result.embeddings])


def closest_chunk(question):
    q_result = client.models.embed_content(model=EMBED_MODEL, contents=question)
    q_vector = np.array(q_result.embeddings[0].values)
    # Cosine similarity: how closely two lists of numbers point the same way.
    scores = chunk_vectors @ q_vector / (
        np.linalg.norm(chunk_vectors, axis=1) * np.linalg.norm(q_vector)
    )
    best = int(np.argmax(scores))
    return chunks[best], float(scores[best])


MIN_SCORE = 0.6

question = "How can I give one person extra access without touching their profile?"

chunk, score = closest_chunk(question)
print("Closest chunk:", chunk)
print("Similarity score:", round(score, 3))

if score < MIN_SCORE:
    print("I couldn't find that in the knowledge base.")
else:
    response = client.models.generate_content(
        model=CHAT_MODEL,
        config=types.GenerateContentConfig(
            system_instruction="Answer using only the context provided. If the context does not contain the answer, say you don't know."
        ),
        contents=f"Context:\n{chunk}\n\nQuestion: {question}",
    )
    print("Answer:", response.text)