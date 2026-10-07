from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import Document, Extraction
from app.db.session import get_db

router = APIRouter(prefix="/evals", tags=["evals"])


@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    rows = db.execute(select(Document.status, func.count()).group_by(Document.status)).all()
    by_status = {status: count for status, count in rows}

    # only documents that finished processing count for automation rate
    finished = sum(by_status.get(s, 0) for s in ("auto_approved", "needs_review", "reviewed"))
    automated = by_status.get("auto_approved", 0)

    extractions = db.scalars(select(Extraction)).all()
    total = len(extractions)
    fallback = sum(1 for e in extractions if e.model_used != "ollama")

    return {
        "total_documents": sum(by_status.values()),
        "by_status": by_status,
        "automation_rate": round(automated / finished * 100, 1) if finished else 0,
        "avg_cost": round(sum(e.cost for e in extractions) / total, 4) if total else 0,
        "fallback_rate": round(fallback / total * 100, 1) if total else 0,
    }