KEY_FIELDS = ["invoice_number", "invoice_date", "seller_gstin", "total_amount"]


def field_scores(fields: dict, issues: list[dict]) -> dict:
    scores = {}
    for name, value in fields.items():
        empty = value in (None, "", [])
        scores[name] = 0.0 if empty else 0.9

    # a failed check makes us doubt every field it touches
    for issue in issues:
        for name in issue["fields"]:
            if name in scores:
                scores[name] = min(scores[name], 0.4)

    return scores


def overall_score(scores: dict, key_fields: list[str]) -> float:
    values = [scores.get(name, 0.0) for name in key_fields]
    return round(sum(values) / len(values), 2)