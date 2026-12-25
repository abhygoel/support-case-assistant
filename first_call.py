from google import genai
from google.genai import types

client = genai.Client()

response = client.models.generate_content(
    model="gemini-3.5-flash",
    config=types.GenerateContentConfig(
        system_instruction="You are a Salesforce support assistant. Answer as exactly three short bullet points, in simple English for a new user."
    ),
    contents="What is a Salesforce Flow?",
)

print(response.text)