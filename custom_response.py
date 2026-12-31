"""Read bounded single JSON or newline-delimited model responses."""
import json


def read_custom(stream, limit=2_000_000):
    raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Custom response too large")
    try:
        records = [json.loads(raw)]
    except json.JSONDecodeError:
        records = [json.loads(line) for line in raw.splitlines() if line.strip()]
    pieces = []
    for item in records:
        if not isinstance(item, dict) or "error" in item:
            raise ValueError("Invalid response from custom endpoint")
        if "steps" in item and "conclusion" in item and len(records) == 1:
            return json.dumps(item, ensure_ascii=False)
        value = item.get("response") or item.get("text") or ""
        if not isinstance(value, str) or (not value and not item.get("done")):
            raise ValueError("Expected a text or response field")
        pieces.append(value)
    if any("done" in item for item in records) and records[-1].get("done") is not True:
        raise ValueError("Incomplete custom response")
    result = "".join(pieces)
    if not result.strip():
        raise ValueError("Empty custom response")
    return result
