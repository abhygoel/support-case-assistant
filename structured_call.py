from typing import Literal

from google import genai
from google.genai import types
from pydantic import BaseModel, Field


class CaseInfo(BaseModel):
    priority: Literal["High", "Medium", "Low"] = Field(description="How urgent the issue is.")
    product: str = Field(description="The product or feature the customer mentions.")
    sentiment: Literal["Positive", "Neutral", "Negative"] = Field(description="The customer's mood.")
    summary: str = Field(description="One short sentence describing the issue.")
    needs_callback: bool = Field(description="True if the customer asks for a call or is clearly upset enough to need one.")


email = """
Hi team, our checkout page has been showing an error since this morning.
Customers can't pay and we are losing orders. This is the third time this
month. Please fix it today, I'm really frustrated.
"""

client = genai.Client()

response = client.models.generate_content(
    model="gemini-3.5-flash",
    config=types.GenerateContentConfig(
        system_instruction="You read customer emails and fill in a support case.",
        response_mime_type="application/json",
        response_schema=CaseInfo,
    ),
    contents=email,
)

case = response.parsed
print(case.priority)
print(case.product)
print(case.sentiment)
print(case.summary)
print(case.needs_callback)