import json


def parse_json(raw: str) -> dict | None:
    text = raw.strip()
    # remove ```json fences if the model added them
    if text.startswith("```"):
        text = text.strip("`")
        text = text.removeprefix("json").strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None