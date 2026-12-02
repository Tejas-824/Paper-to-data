def _text(value):
    return " ".join(str(value).lower().split()) if value is not None else None


def _number(value):
    return round(float(value), 2) if value is not None else None


def _digits(value) -> str:
    return "".join(ch for ch in str(value) if ch.isdigit()) if value is not None else ""


def _list_key(field: str, items) -> list:
    items = items or []
    if field == "line_items":
        return sorted(_number(i.get("amount")) or 0 for i in items)
    if field == "education":
        return sorted(_text(i.get("institution")) or "" for i in items)
    return sorted(_text(i) or "" for i in items)


def _same(field: str, truth, predicted) -> bool:
    # truth is empty: the model should also say empty
    if truth is None:
        return predicted in (None, "", 0, [])

    if isinstance(truth, list):
        try:
            return _list_key(field, truth) == _list_key(field, predicted)
        except (AttributeError, TypeError):
            return False  # model returned the wrong shape

    if isinstance(truth, (int, float)):
        try:
            return _number(truth) == _number(predicted)
        except (TypeError, ValueError):
            return False

    if field == "phone":
        return _digits(truth) == _digits(predicted)

    return _text(truth) == _text(predicted)


def compare_fields(truth: dict, predicted: dict, fields: list[str]) -> dict:
    return {f: _same(f, truth.get(f), predicted.get(f)) for f in fields}