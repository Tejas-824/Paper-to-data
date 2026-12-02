from sqlalchemy.orm import Session

from app.db.models import LlmCall

# price per call in USD. Both are 0 on the free setup,
# change the numbers if you ever move to a paid plan
PRICE_PER_CALL = {"ollama": 0.0, "gemini": 0.0}


def call_cost(provider: str) -> float:
    return PRICE_PER_CALL.get(provider, 0.0)


def record_call(db: Session, document_id: int | None, provider: str) -> None:
    db.add(LlmCall(document_id=document_id, provider=provider, cost=call_cost(provider)))
    db.commit()  # commit now, so the call is counted even if the job fails later