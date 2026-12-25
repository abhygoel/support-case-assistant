"""Write one line per event to trace.jsonl, so you can see what the assistant did and why."""
import json
import time
import uuid
from datetime import datetime

from google.genai import types

RUN_ID = uuid.uuid4().hex[:8]  # ties together all the lines from one run
LOG_FILE = "trace.jsonl"


def log(step: str, **details):
    record = {"time": datetime.now().isoformat(timespec="seconds"), "run": RUN_ID, "step": step, **details}
    with open(LOG_FILE, "a") as file:
        file.write(json.dumps(record) + "\n")


def traced(step: str, call, **request):
    """Make a model call and log how long it took, what it used and whether it failed."""
    start = time.perf_counter()
    details = {"model": request.get("model")}
    try:
        response = call(**request)
        details["status"] = "ok"
        # Only Gemini replies carry token counts. A Salesforce connection invents
        # an object for any attribute name, so check the response type first.
        usage = response.usage_metadata if isinstance(response, types.GenerateContentResponse) else None
        if usage:
            details["input_tokens"] = usage.prompt_token_count or 0
            details["output_tokens"] = (usage.candidates_token_count or 0) + (usage.thoughts_token_count or 0)
        return response
    except Exception as error:
        details["status"] = "error"
        details["error"] = f"{type(error).__name__} {getattr(error, 'code', '')}".strip()
        raise
    finally:
        details["seconds"] = round(time.perf_counter() - start, 2)
        log(step, **details)