import time

from app.config import settings
from app.db.models import Document
from app.db.session import SessionLocal
from app.pipeline.extractor import run_extraction
from app.queue.claim import claim_job


def process_one() -> bool:
    """Returns True if a job was handled, False if the queue was empty."""
    with SessionLocal() as db:
        job = claim_job(db)
        if job is None:
            return False

        doc = db.get(Document, job.document_id)
        doc.status = "processing"
        db.commit()

        try:
            run_extraction(db, doc)
            job.status = "done"
            job.error = None
        except Exception as error:
            db.rollback()
            job = db.get(type(job), job.id)
            doc = db.get(Document, job.document_id)
            job.error = str(error)[:500]

            if job.attempts >= settings.max_attempts:
                job.status = "failed"  # give up
                doc.status = "failed"
                doc.error = job.error
            else:
                job.status = "queued"  # try again
                doc.status = "queued"
        db.commit()
        return True


if __name__ == "__main__":
    print("Worker started. Waiting for jobs...")
    while True:
        if not process_one():
            time.sleep(settings.poll_seconds)