import re

PATTERNS = [
    r"ignore (all |any |the )*(previous|above|prior) (instructions|prompts?)",
    r"disregard .{0,30}instructions",
    r"you are now",
    r"system prompt",
    r"act as (a|an) ",
    r"do not follow",
]


def find_injection(text: str) -> list[str]:
    lower = text.lower()
    return [p for p in PATTERNS if re.search(p, lower)]