import re

KEYWORDS = {
    "invoice": ["invoice", "gstin", "hsn", "cgst", "sgst", "igst", "subtotal",
                "bill to", "tax invoice", "qty", "rate", "total"],
    "resume": ["resume", "curriculum vitae", "experience", "education", "skills",
               "projects", "objective", "linkedin", "certifications", "email"],
}


def _hits(text: str, words: list[str]) -> int:
    return sum(1 for w in words if re.search(rf"\b{re.escape(w)}\b", text))


def classify(text: str) -> tuple[str, float]:
    lower = text.lower()
    hits = {name: _hits(lower, words) for name, words in KEYWORDS.items()}
    ranked = sorted(hits.items(), key=lambda item: item[1], reverse=True)
    (best, best_hits), (_, second_hits) = ranked[0], ranked[1]

    confidence = best_hits / (best_hits + second_hits) if best_hits + second_hits else 0.0

    # need enough evidence AND a clear lead over the other type
    if best_hits < 3 or best_hits - second_hits < 2:
        return "unknown", confidence
    return best, confidence