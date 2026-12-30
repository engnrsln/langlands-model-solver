"""Constrain Ollama analysis output using its structured JSON mode."""
from solver_core import STATUSES

FIELDS = {
    "title": {"type": "string"},
    "content": {"type": "string", "minLength": 1},
    "status": {"type": "string", "enum": list(STATUSES)},
    "claim": {"type": "string", "maxLength": 160},
    "formula": {"type": "string"},
}
SCHEMA = {
    "type": "object",
    "properties": {
        "steps": {
            "type": "array", "minItems": 1, "maxItems": 20,
            "items": {"type": "object", "properties": FIELDS,
                      "required": list(FIELDS), "additionalProperties": False},
        },
        "conclusion": {"type": "string"},
    },
    "required": ["steps", "conclusion"],
    "additionalProperties": False,
}


def payload(model, prompt, structured=False, tokens=1500, max_steps=20):
    data = {"model": model, "prompt": prompt, "stream": False,
            "options": {"num_predict": tokens, "temperature": 0.2}}
    if structured:
        from copy import deepcopy
        data["format"] = deepcopy(SCHEMA)
        data["format"]["properties"]["steps"]["maxItems"] = max_steps
    return data
