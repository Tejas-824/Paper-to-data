import random

from app.config import settings


def should_sample() -> bool:
    return random.random() < settings.sample_rate