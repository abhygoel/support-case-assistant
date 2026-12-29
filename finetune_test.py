"""Ask the small model before and after training, using emails it never saw."""
from mlx_lm import generate, load

from finetune_data import SYSTEM

MODEL = "mlx-community/Qwen2.5-0.5B-Instruct-4bit"

TESTS = [
    ("Money left our account two times for one subscription.", "FIN-2"),
    ("Can you send a corrected bill?", "FIN-2"),
    ("Nobody in my team can get into the portal.", "IAM-1"),
    ("A colleague has left, and her replacement needs a login.", "IAM-1"),
    ("The screen goes blank whenever I click Submit.", "ENG-4"),
    ("Numbers in the monthly chart do not add up.", "ENG-4"),
    ("Could you tell me how to add a column to my view?", "HELP-9"),
    ("Is it possible to change the colour theme?", "HELP-9"),
]


def run(label, adapter_path=None):
    model, tokenizer = load(MODEL, adapter_path=adapter_path)
    print(f"\n--- {label} ---")
    passed = 0
    for email, expected in TESTS:
        messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": email}]
        prompt = tokenizer.apply_chat_template(messages, add_generation_prompt=True)
        answer = generate(model, tokenizer, prompt=prompt, max_tokens=12).strip()
        passed += answer == expected
        print(f"expected {expected:7} got {answer[:40]!r}")
    print(f"Correct: {passed} of {len(TESTS)}")


run("Before training")
run("After training", adapter_path="adapters")