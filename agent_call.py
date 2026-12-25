from google import genai
from google.genai import types

client = genai.Client()
MODEL = "gemini-3.5-flash"

# 1. A normal Python function. Fake data stands in for Salesforce.
CASES = {
    "1001": {"status": "Escalated", "owner": "Priya", "subject": "Checkout page error"},
    "1002": {"status": "Closed", "owner": "Sam", "subject": "Dashboard font size"},
}


def get_case_status(case_id: str) -> dict:
    return CASES.get(case_id, {"error": "Case not found"})

def find_cases_by_status(status: str) -> dict:
    matches = [
        {"case_id": case_id, "subject": info["subject"], "owner": info["owner"]}
        for case_id, info in CASES.items()
        if info["status"].lower() == status.lower()
    ]
    return {"cases": matches}


# 2. Describe the function to the model: its name, purpose and inputs.
get_case_status_declaration = types.FunctionDeclaration(
    name="get_case_status",
    description="Looks up a support case by its ID and returns its status, owner and subject.",
    parameters={
        "type": "object",
        "properties": {
            "case_id": {"type": "string", "description": "The case ID, for example 1001."}
        },
        "required": ["case_id"],
    },
)

find_cases_by_status_declaration = types.FunctionDeclaration(
    name="find_cases_by_status",
    description="Lists all support cases that have a given status, such as Escalated or Closed.",
    parameters={
        "type": "object",
        "properties": {
            "status": {"type": "string", "description": "The case status, for example Escalated."}
        },
        "required": ["status"],
    },
)

config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[
        get_case_status_declaration,
        find_cases_by_status_declaration,
    ])],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

# 3. The loop.
history = [
    types.Content(role="user", parts=[types.Part(text="Which cases are escalated, and what is the status of case 1002?")])
]

for step in range(5):  # a cap, so a confused model cannot loop forever
    response = client.models.generate_content(model=MODEL, contents=history, config=config)
    reply = response.candidates[0].content
    history.append(reply)  # keep the model's own reply exactly as it came

    calls = [p.function_call for p in reply.parts if p.function_call]
    if not calls:
        print("Final answer:", response.text)
        break

    result_parts = []
    for call in calls:
        print("Model asked for:", call.name, dict(call.args))
        tools_by_name = {
            "get_case_status": get_case_status,
            "find_cases_by_status": find_cases_by_status,
        }
        result = tools_by_name[call.name](**call.args)
        result_parts.append(
            types.Part(
                function_response=types.FunctionResponse(
                    id=call.id, name=call.name, response=result
                )
            )
        )
    history.append(types.Content(role="user", parts=result_parts))