from datetime import date, datetime, time

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.db.models import LlmCall


def fallback_allowed(db: Session | None) -> bool:
    if db is None:  # evals run without a database session
        return True
    start_of_day = datetime.combine(date.today(), time.min)
    used = db.scalar(
        select(func.count())
        .select_from(LlmCall)
        .where(LlmCall.provider == "gemini", LlmCall.created_at >= start_of_day)
    )
    return (used or 0) < settings.gemini_daily_limit