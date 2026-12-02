from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import Document, EvalRun, EvalSummary, Extraction, Review
from app.db.session import get_db

router = APIRouter(prefix="/evals", tags=["evals"])


def _run(s: EvalSummary) -> dict:
    return {
        "run_id": s.run_id, "version": s.version, "doc_type": s.doc_type,
        "n_docs": s.n_docs, "field_accuracy": s.field_accuracy,
        "automation_rate": s.automation_rate, "silent_error_rate": s.silent_error_rate,
        "avg_cost": s.avg_cost, "fallback_rate": s.fallback_rate,
        "avg_seconds": s.avg_seconds, "created_at": s.created_at,
    }


@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    rows = db.execute(select(Document.status, func.count()).group_by(Document.status)).all()
    by_status = {status: count for status, count in rows}

    # only finished documents count for the automation rate
    finished = sum(by_status.get(s, 0) for s in ("auto_approved", "needs_review", "reviewed"))
    automated = by_status.get("auto_approved", 0)

    extractions = db.scalars(select(Extraction)).all()
    total = len(extractions)
    fallback = sum(1 for e in extractions if e.model_used != "gemini")

    return {
        "total_documents": sum(by_status.values()),
        "by_status": by_status,
        "automation_rate": round(automated / finished * 100, 1) if finished else 0,
        "avg_cost": round(sum(e.cost for e in extractions) / total, 4) if total else 0,
        "fallback_rate": round(fallback / total * 100, 1) if total else 0,
    }


@router.get("/runs")
def runs(db: Session = Depends(get_db)):
    items = db.scalars(select(EvalSummary).order_by(EvalSummary.id.desc()).limit(20)).all()
    return [_run(s) for s in items]


@router.get("/runs/{run_id}")
def run_detail(run_id: str, db: Session = Depends(get_db)):
    rows = db.scalars(select(EvalRun).where(EvalRun.run_id == run_id).order_by(EvalRun.id)).all()
    if not rows:
        raise HTTPException(status_code=404, detail="Run not found")
    return [
        {"pdf_kind": r.pdf_kind, "field": r.field, "accuracy": r.accuracy, "n_docs": r.n_docs}
        for r in rows
    ]


@router.get("/sampling")
def sampling(db: Session = Depends(get_db)):
    # of the random checks a human finished, how many did the human change?
    docs = db.scalars(
        select(Document).where(Document.sampled.is_(True), Document.status == "reviewed")
    ).all()

    changed = 0
    for doc in docs:
        extraction = db.scalar(
            select(Extraction).where(Extraction.document_id == doc.id).order_by(Extraction.id.desc())
        )
        review = db.scalar(
            select(Review).where(Review.document_id == doc.id).order_by(Review.id.desc())
        )
        if extraction and review and extraction.fields != review.corrected_fields:
            changed += 1

    count = len(docs)
    return {
        "sampled_reviewed": count,
        "changed": changed,
        "error_rate": round(changed / count * 100, 1) if count else 0,
    }