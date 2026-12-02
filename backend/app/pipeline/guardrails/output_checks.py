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
    # lowercase, no spaces, and look-alike characters treated as the same,
    # so a repaired "09AB" still matches OCR text that says "O9AB"
    text = re.sub(r"\s+", "", str(value).lower())
    return text.replace("o", "0").replace("i", "1").replace("l", "1")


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