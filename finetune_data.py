"""Make practice examples that teach a small model our team's own desk codes. All made up."""
import json
import os
import random

random.seed(1)  # same files every run

SYSTEM = "Reply with the desk code for this customer email."

# The codes are invented, so the model cannot know them without training.
DESKS = {
    "FIN-2": ["we were billed twice this month", "the invoice amount looks wrong", "please refund our last payment",
              "where can I download the receipt", "our card was charged after we cancelled"],
    "IAM-1": ["I cannot log in", "my password reset link does not work", "our new joiner needs access",
              "the account is locked", "the sign-in code never arrives"],
    "ENG-4": ["the export button fails with an error", "the page crashes when I save", "search returns no results since today",
              "the report shows wrong totals", "file upload gets stuck"],
    "HELP-9": ["how do I change the dashboard layout", "can I rename a report", "where is the setting for dark mode",
               "is there a guide for adding filters", "what is the way to schedule a report"],
}
OPENINGS = ["Hi, ", "Hello team, ", "Good morning, ", "", "Hey, "]
ENDINGS = [".", ". Please help.", ". Thanks!", ". This is urgent.", ". No rush."]


def example(code, issue):
    email = random.choice(OPENINGS) + issue + random.choice(ENDINGS)
    return {"messages": [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": email},
        {"role": "assistant", "content": code},
    ]}


os.makedirs("desk_data", exist_ok=True)
for name, per_issue in [("train", 8), ("valid", 2)]:
    rows = [example(code, issue) for code, issues in DESKS.items() for issue in issues for _ in range(per_issue)]
    random.shuffle(rows)
    with open(f"desk_data/{name}.jsonl", "w") as file:
        file.write("".join(json.dumps(row) + "\n" for row in rows))
    print(f"{name}: {len(rows)} examples")