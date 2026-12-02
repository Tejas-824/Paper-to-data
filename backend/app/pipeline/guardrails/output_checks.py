import json
import re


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


def _squash(value) -> str:
    # lowercase and no spaces, so "AB 123" matches "ab123"
    return re.sub(r"\s+", "", str(value).lower())


def missing_in_source(fields: dict, text: str, names: list[str]) -> list[dict]:
    haystack = _squash(text)
    issues = []
    for name in names:
        value = fields.get(name)
        if value and _squash(value) not in haystack:
            issues.append({
                "fields": [name],
                "message": f"{name} was not found in the document text, the AI may have made it up",
            })
    return issues