from sqlalchemy.orm import Session

from app.db.models import Job


def enqueue(db: Session, document_id: int) -> None:
    db.add(Job(document_id=document_id))