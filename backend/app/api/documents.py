import hashlib
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.db.models import Document, Extraction, Review
from app.db.session import get_db
from app.pipeline.doc_types import DOC_TYPES
from app.pipeline.guardrails.input_checks import check_pdf, check_upload
from app.pipeline.router import detect_kind
from app.queue.enqueue import enqueue

router = APIRouter(prefix="/documents", tags=["documents"])


def _summary(doc: Document) -> dict:
    return {
        "id": doc.id,
        "name": doc.original_name,
        "doc_type": doc.doc_type,
        "pdf_kind": doc.pdf_kind,
        "status": doc.status,
        "error": doc.error,
        "created_at": doc.created_at,
    }


@router.post("", status_code=201)
async def upload(
    file: UploadFile = File(...),
    doc_type: str = Form("auto"),
    db: Session = Depends(get_db),
):
    content = await file.read()

    if doc_type != "auto" and doc_type not in DOC_TYPES:
        raise HTTPException(status_code=400, detail="Unknown document type")

    file_hash = hashlib.sha256(content).hexdigest()

    # same file uploaded before? just return the old one
    existing = db.scalar(select(Document).where(Document.file_hash == file_hash))
    if existing:
        return {**_summary(existing), "duplicate": True}

    try:
        check_upload(file.filename, len(content))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    storage = Path(settings.storage_dir)
    storage.mkdir(exist_ok=True)
    path = storage / f"{file_hash}{Path(file.filename).suffix.lower()}"
    path.write_bytes(content)

    try:
        if path.suffix == ".pdf":
            check_pdf(path)
        kind = detect_kind(path)
    except ValueError as error:
        path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=str(error))

    doc = Document(
        file_hash=file_hash,
        original_name=file.filename,
        file_path=str(path),
        doc_type=doc_type,
        pdf_kind=kind,
    )
    db.add(doc)
    db.flush()  # gives us doc.id before commit
    enqueue(db, doc.id)
    db.commit()
    return {**_summary(doc), "duplicate": False}


@router.get("")
def list_documents(db: Session = Depends(get_db)):
    docs = db.scalars(select(Document).order_by(Document.id.desc()).limit(100)).all()
    return [_summary(doc) for doc in docs]


@router.get("/{doc_id}")
def get_document(doc_id: int, db: Session = Depends(get_db)):
    doc = db.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    extraction = db.scalar(
        select(Extraction).where(Extraction.document_id == doc_id).order_by(Extraction.id.desc())
    )
    review = db.scalar(
        select(Review).where(Review.document_id == doc_id).order_by(Review.id.desc())
    )

    result = _summary(doc)
    result["extraction"] = None
    if extraction:
        result["extraction"] = {
            # a human correction wins over the AI answer
            "fields": review.corrected_fields if review else extraction.fields,
            "confidence": extraction.confidence,
            "issues": extraction.issues,
            "overall": extraction.overall,
            "model_used": extraction.model_used,
            "cost": extraction.cost,
        }
    return result


@router.delete("/{doc_id}", status_code=204)
def delete_document(doc_id: int, db: Session = Depends(get_db)):
    doc = db.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    Path(doc.file_path).unlink(missing_ok=True)
    db.delete(doc)
    db.commit()


class TypeChoice(BaseModel):
    doc_type: str


@router.post("/{doc_id}/type")
def set_type(doc_id: int, body: TypeChoice, db: Session = Depends(get_db)):
    if body.doc_type not in DOC_TYPES:
        raise HTTPException(status_code=400, detail="Unknown document type")
    doc = db.get(Document, doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # put it back in the queue with the chosen type
    doc.doc_type = body.doc_type
    doc.status = "queued"
    doc.error = None
    enqueue(db, doc.id)
    db.commit()
    return _summary(doc)