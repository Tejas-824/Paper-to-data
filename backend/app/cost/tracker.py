# price per model call in USD. Both are 0 on the free setup,
# change the numbers here if you ever move to a paid plan
PRICE_PER_CALL = {
    "ollama": 0.0,
    "gemini": 0.0,
}


def call_cost(model: str) -> float:
    return PRICE_PER_CALL.get(model, 0.0)