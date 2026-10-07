from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Document, Review
from app.db.session import get_db

router = APIRouter(prefix="/review", tags=["review"])


class Correction(BaseModel):
    fields: dict


@router.get("/queue")
def review_queue(db: Session = Depends(get_db)):
    docs = db.scalars(
        select(Document).where(Document.status == "needs_review").order_by(Document.id)
    ).all()
    return [
        {"id": d.id, "name": d.original_name, "doc_type": d.doc_type, "pdf_kind": d.pdf_kind}
        for d in docs
    ]


@router.post("/{doc_id}")
def submit_review(doc_id: int, body: Correction, db: Session = Depends(get_db)):
    doc = db.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    db.add(Review(document_id=doc_id, corrected_fields=body.fields))
    doc.status = "reviewed"
    db.commit()
    return {"ok": True}